from pydantic import BaseModel


class ResourceEstimate(BaseModel):
    tonnage: str = "Not disclosed"
    grade: str = "Not disclosed"
    metal_content: str = "Not disclosed"


class ResourceExtraction(BaseModel):
    indicated_resources: ResourceEstimate
    inferred_resources: ResourceEstimate
    source_url: str
    extraction_method: str
    confidence: float
