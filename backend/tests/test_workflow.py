import pytest
from app.orchestration import workflow as flow
from app.schemas import AdvisoryFinding, ImageFinding, PlanFinding


@pytest.mark.asyncio
async def test_workflow_stops_after_image_failure(monkeypatch):
    async def fail(*args):
        raise RuntimeError('service down')
    monkeypatch.setattr(flow, 'analyze_image', fail)
    result = await flow.workflow.ainvoke({'image': b'x', 'mime': 'image/png', 'crop_name': 'Rice', 'growth_stage': 'Vegetative', 'logs': []})
    assert result['error'] == 'crop_image_analysis failed'
    assert len(result['logs']) == 1


@pytest.mark.asyncio
async def test_workflow_runs_three_specialists(monkeypatch):
    calls = []
    async def image(*args):
        calls.append('image')
        return ImageFinding(image_suitable=False, visible_symptoms=[], possible_disease=None, confidence=0.1, uncertainty='Blurry')
    async def advisory(*args):
        calls.append('advisory')
        return AdvisoryFinding(disease_explanation='Image is unclear', prevention_recommendations=[], treatment_guidance=['Retake photo'], knowledge_sources=[])
    async def plan(*args):
        calls.append('plan')
        return PlanFinding(plan_title='Retake photo', plan_description='Observe', start_date='2026-01-01', end_date='2026-01-31', tasks=[])
    monkeypatch.setattr(flow, 'analyze_image', image)
    monkeypatch.setattr(flow, 'create_advisory', advisory)
    monkeypatch.setattr(flow, 'create_plan', plan)
    result = await flow.workflow.ainvoke({'image': b'x', 'mime': 'image/png', 'crop_name': 'Rice', 'growth_stage': 'Vegetative', 'logs': []})
    assert calls == ['image', 'advisory', 'plan']
    assert not result.get('error')
    assert len(result['logs']) == 3

