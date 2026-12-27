import logging
from app.schemas import ImageFinding
from app.services.gemini import generate_json

logger = logging.getLogger(__name__)
SYSTEM_PROMPT = """You are the Crop Image Analysis Agent. Examine only visible evidence in the supplied crop image. Return JSON with image_suitable (boolean), crop_type (string or null), visible_symptoms (array of strings), possible_disease (string or null), confidence (number 0 to 1), and uncertainty (string). If the image is blurry, not a crop leaf, or insufficient, set image_suitable false, possible_disease null, and low confidence. A photo alone cannot confirm a diagnosis. Never invent invisible symptoms or claim laboratory certainty."""


async def analyze_image(image: bytes, mime: str, crop_name: str, growth_stage: str, notes: str | None) -> ImageFinding:
    logger.info("Crop image agent started")
    data = await generate_json(SYSTEM_PROMPT, {"user_crop": crop_name, "growth_stage": growth_stage, "user_notes": notes or ""}, image, mime)
    result = ImageFinding.model_validate(data)
    if not result.image_suitable:
        result.possible_disease = None
        result.confidence = min(result.confidence, 0.3)
    logger.info("Crop image agent completed; suitable=%s", result.image_suitable)
    return result

