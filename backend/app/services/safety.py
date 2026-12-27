import re

DOSE_PATTERN = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:mg|g|kg|ml|l|litres?|liters?|grams?)\s*(?:/\s*(?:l|litres?|liters?|ha|acre|plant))?\b|\b\d+(?:[.,]\d+)?\s*%", re.IGNORECASE)
DOSE_REPLACEMENT = "If a crop protection product is needed, consult a local agricultural expert and follow the registered product label."


def remove_unsupported_dose(text: str) -> str:
    return DOSE_REPLACEMENT if DOSE_PATTERN.search(text) else text

