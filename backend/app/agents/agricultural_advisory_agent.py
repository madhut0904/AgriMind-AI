import logging
from app.schemas import AdvisoryFinding, ImageFinding
from app.services.gemini import generate_json
from app.services.knowledge import retrieve_guidance
from app.services.safety import remove_unsupported_dose

logger = logging.getLogger(__name__)
SYSTEM_PROMPT = """You are the Agricultural Advisory Agent. Use the image finding and the supplied reference guidance. Explain uncertainty and give practical preventive and crop-care advice for the crop, stage, symptoms and location. Return JSON with disease_explanation (string), prevention_recommendations (array of strings), treatment_guidance (array of strings), knowledge_sources (array of objects with title and url). Cite only supplied sources. Do not give pesticide dosage or assert that a visual guess is confirmed. If evidence is weak, say so and suggest a local agricultural expert or plant clinic."""


async def create_advisory(finding: ImageFinding, crop_name: str, growth_stage: str, location: str | None) -> AdvisoryFinding:
    logger.info("Agricultural advisory agent started")
    sources = retrieve_guidance(crop_name, finding.possible_disease)
    data = await generate_json(SYSTEM_PROMPT, {"finding": finding.model_dump(), "crop": crop_name, "growth_stage": growth_stage, "location": location, "reference_guidance": sources})
    result = AdvisoryFinding.model_validate(data)
    result.treatment_guidance = [remove_unsupported_dose(item) for item in result.treatment_guidance]
    if not finding.image_suitable or finding.confidence < 0.6:
        result.disease_explanation = "Image evidence is limited; this is not a confirmed diagnosis. " + result.disease_explanation
        result.treatment_guidance.append("Ask a local agricultural expert or plant clinic to verify the cause before treatment.")
    allowed = {source["url"]: source["title"] for source in sources}
    result.knowledge_sources = [{"title": allowed[item["url"]], "url": item["url"]} for item in result.knowledge_sources if item.get("url") in allowed]
    if not result.knowledge_sources:
        result.knowledge_sources = [{"title": s["title"], "url": s["url"]} for s in sources]
    logger.info("Agricultural advisory agent completed")
    return result

