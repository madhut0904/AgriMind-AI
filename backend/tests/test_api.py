from datetime import date, timedelta
import pytest
from app.database.models import CropAnalysis, CropImage, User
from app.orchestration import workflow as flow
from app.schemas import AdvisoryFinding, ImageFinding, PlanFinding, PlannedTask


def test_auth_and_profile(client, auth_headers):
    assert client.get('/api/auth/me').status_code in (401, 403)
    assert client.get('/api/auth/me', headers=auth_headers).json()['email'] == 'farmer@example.com'
    updated = client.patch('/api/auth/me', headers=auth_headers, json={'full_name': 'New Name', 'location': 'Nashik'})
    assert updated.status_code == 200
    assert updated.json()['location'] == 'Nashik'
    assert client.post('/api/auth/login', json={'email': 'farmer@example.com', 'password': 'wrong'}).status_code == 401


def test_upload_validation(client, auth_headers):
    fields = {'crop_name': 'Tomato', 'growth_stage': 'Vegetative'}
    response = client.post('/api/crops/analyze', headers=auth_headers, data=fields, files={'image': ('bad.png', b'not an image', 'image/png')})
    assert response.status_code == 415
    oversized = client.post('/api/crops/analyze', headers=auth_headers, data=fields, files={'image': ('large.png', b'x' * (8 * 1024 * 1024 + 1), 'image/png')})
    assert oversized.status_code == 413
    assert client.get('/api/crops/history', headers=auth_headers).json() == []


@pytest.mark.parametrize('image_storage', ['local', 'database'])
def test_complete_workflow_and_access(client, db, auth_headers, image_bytes, monkeypatch, tmp_path, image_storage):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'upload_dir', str(tmp_path))
    monkeypatch.setattr(get_settings(), 'image_storage', image_storage)
    async def image(*args):
        return ImageFinding(image_suitable=True, crop_type='Tomato', visible_symptoms=['brown spots'], possible_disease='Possible leaf spot', confidence=0.68, uncertainty='Visual evidence only')
    async def advisory(*args):
        return AdvisoryFinding(disease_explanation='Possible leaf spot; confirmation needed.', prevention_recommendations=['Remove fallen debris'], treatment_guidance=['Ask an extension officer'], knowledge_sources=[{'title': 'FAO', 'url': 'https://www.fao.org/plant-production-protection/about/en/'}])
    async def plan(*args):
        today = date.today()
        return PlanFinding(plan_title='Tomato care', plan_description='Monitor leaves', start_date=today, end_date=today + timedelta(days=30), tasks=[PlannedTask(task_name='Inspect leaves', task_description='Check symptoms', scheduled_date=today, priority='medium', cadence='daily')])
    monkeypatch.setattr(flow, 'analyze_image', image)
    monkeypatch.setattr(flow, 'create_advisory', advisory)
    monkeypatch.setattr(flow, 'create_plan', plan)
    result = client.post('/api/crops/analyze', headers=auth_headers, data={'crop_name': 'Tomato', 'growth_stage': 'Vegetative'}, files={'image': ('leaf.png', image_bytes, 'image/png')})
    assert result.status_code == 201, result.text
    analysis = result.json()
    assert analysis['predicted_disease'] == 'Possible leaf spot'
    assert len(analysis['logs']) == 3
    assert analysis['plan']['tasks'][0]['status'] == 'pending'
    analysis_id, task_id = analysis['id'], analysis['plan']['tasks'][0]['id']
    image_response = client.get(f'/api/crops/{analysis_id}/image', headers=auth_headers)
    assert image_response.status_code == 200
    assert image_response.content == image_bytes
    if image_storage == 'database':
        assert db.get(CropImage, analysis_id).content == image_bytes
        assert list(tmp_path.iterdir()) == []
    assert len(client.get('/api/crops/history', headers=auth_headers).json()) == 1
    assert client.get(f'/api/advisory/{analysis_id}', headers=auth_headers).status_code == 200
    assert client.post('/api/plans/generate', headers=auth_headers, json={'analysis_id': analysis_id}).json()['id'] == analysis['plan']['id']
    assert client.patch(f'/api/tasks/{task_id}', headers=auth_headers, json={'status': 'completed'}).json()['status'] == 'completed'
    other = client.post('/api/auth/register', json={'full_name': 'Other Farmer', 'email': 'other@example.com', 'password': 'safe-password-456'}).json()
    other_headers = {'Authorization': f"Bearer {other['access_token']}"}
    assert client.get(f'/api/crops/{analysis_id}', headers=other_headers).status_code == 404
    assert client.get(f'/api/crops/{analysis_id}/image', headers=other_headers).status_code == 404
    assert client.patch(f'/api/tasks/{task_id}', headers=other_headers, json={'status': 'completed'}).status_code == 404
    assert client.delete(f'/api/crops/{analysis_id}', headers=auth_headers).status_code == 204
    assert db.query(CropAnalysis).count() == 0
    assert db.get(CropImage, analysis_id) is None
    assert db.query(User).count() == 2

