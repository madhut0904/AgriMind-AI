import pytest
from app.agents import agricultural_advisory_agent as advisory_agent
from app.agents import crop_analysis_agent as crop_agent
from app.agents import farm_planning_agent as plan_agent
from app.schemas import AdvisoryFinding, ImageFinding


@pytest.mark.asyncio
async def test_image_agent_reduces_confidence_for_unsuitable_image(monkeypatch):
    async def fake(*args, **kwargs):
        return {"image_suitable": False, "crop_type": None, "visible_symptoms": [], "possible_disease": "Rust", "confidence": 0.92, "uncertainty": "Blurred"}
    monkeypatch.setattr(crop_agent, "generate_json", fake)
    result = await crop_agent.analyze_image(b"photo", "image/png", "Wheat", "Vegetative", None)
    assert result.possible_disease is None
    assert result.confidence <= 0.3


@pytest.mark.asyncio
async def test_advisory_agent_filters_unverified_sources(monkeypatch):
    async def fake(*args, **kwargs):
        return {"disease_explanation": "Possible symptoms need confirmation.", "prevention_recommendations": ["Inspect plants"], "treatment_guidance": ["Apply 2 ml/l fungicide"], "knowledge_sources": [{"title": "Fake", "url": "https://invalid.example"}]}
    monkeypatch.setattr(advisory_agent, "generate_json", fake)
    finding = ImageFinding(image_suitable=True, visible_symptoms=["spots"], possible_disease="Rust", confidence=0.5, uncertainty="Photo only")
    result = await advisory_agent.create_advisory(finding, "Wheat", "Vegetative", "Pune")
    assert result.knowledge_sources
    assert all("invalid.example" not in s["url"] for s in result.knowledge_sources)
    assert "2 ml" not in " ".join(result.treatment_guidance)
    assert "not a confirmed diagnosis" in result.disease_explanation


@pytest.mark.asyncio
async def test_plan_agent_validates_task_dates(monkeypatch):
    async def fake(*args, **kwargs):
        return {"plan_title": "Wheat care", "plan_description": "Observe", "start_date": "2026-01-01", "end_date": "2026-01-31", "tasks": [{"task_name": "Inspect", "task_description": "Inspect leaves", "scheduled_date": "2026-02-01", "priority": "medium", "cadence": "weekly"}]}
    monkeypatch.setattr(plan_agent, "generate_json", fake)
    finding = ImageFinding(image_suitable=True, visible_symptoms=[], possible_disease=None, confidence=0.4, uncertainty="Photo only")
    advice = AdvisoryFinding(disease_explanation="Unknown", prevention_recommendations=[], treatment_guidance=[], knowledge_sources=[])
    with pytest.raises(ValueError):
        await plan_agent.create_plan(finding, advice, "Wheat", "Vegetative", None)

