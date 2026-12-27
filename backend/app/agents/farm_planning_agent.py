import logging
from datetime import date
from app.schemas import AdvisoryFinding, ImageFinding, PlanFinding
from app.services.gemini import generate_json
from app.services.safety import remove_unsupported_dose

logger = logging.getLogger(__name__)
SYSTEM_PROMPT = """You are the Farm Planning Agent. Create a cautious, practical crop-care calendar based on the image finding and advisory. Return JSON with plan_title, plan_description, start_date (YYYY-MM-DD), end_date (YYYY-MM-DD), and tasks (array). Each task has task_name, task_description, scheduled_date (YYYY-MM-DD), priority (low/medium/high), cadence (daily/weekly/monthly). Include daily, weekly and monthly tasks over roughly 30 days. Never make weather-specific claims: no weather data is supplied. Never prescribe pesticide dosage. Adapt to crop growth stage and location. If the image was unsuitable, emphasize observation and obtaining a clearer photo or expert review."""


async def create_plan(finding: ImageFinding, advisory: AdvisoryFinding, crop_name: str, growth_stage: str, location: str | None) -> PlanFinding:
    logger.info("Farm planning agent started")
    data = await generate_json(SYSTEM_PROMPT, {"today": date.today().isoformat(), "finding": finding.model_dump(), "advisory": advisory.model_dump(), "crop": crop_name, "growth_stage": growth_stage, "location": location})
    result = PlanFinding.model_validate(data)
    for task in result.tasks:
        task.task_description = remove_unsupported_dose(task.task_description)
    if result.end_date < result.start_date or any(t.scheduled_date < result.start_date or t.scheduled_date > result.end_date for t in result.tasks):
        raise ValueError("Plan dates are inconsistent")
    if not {"daily", "weekly", "monthly"}.issubset({task.cadence for task in result.tasks}):
        raise ValueError("Plan must include daily, weekly and monthly tasks")
    logger.info("Farm planning agent completed; tasks=%s", len(result.tasks))
    return result

