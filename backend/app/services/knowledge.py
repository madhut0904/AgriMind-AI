"""Conservative local guidance with public reference pages for source checking."""

SOURCES = [
    {"title": "FAO Integrated Pest Management", "url": "https://www.fao.org/pest-and-pesticide-management/integrated-pest-management/en", "guidance": "Observe crops regularly, use prevention and non-chemical control first, and seek local guidance for interventions."},
    {"title": "FAO Plant Production and Protection", "url": "https://www.fao.org/plant-production-protection/about/en/", "guidance": "Monitoring, early warning and preventive crop protection support plant health."},
    {"title": "CABI PlantwisePlus", "url": "https://www.cabi.org/plantwiseplus/", "guidance": "Local plant clinics and extension services can help confirm diagnoses and recommend locally appropriate management."},
]


def retrieve_guidance(crop_name: str, disease: str | None) -> list[dict[str, str]]:
    # General sources only; no disease-specific claim is attributed to them.
    return SOURCES

