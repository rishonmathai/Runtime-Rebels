from pydantic import BaseModel
from typing import List, Optional

class OCRRequest(BaseModel):
    file_key: str
    doc_type: Optional[str] = ""

class ExtractedFieldSchema(BaseModel):
    field_name: str
    field_value: str
    confidence: float

class OCRResponse(BaseModel):
    success: bool
    raw_text: str
    extracted_fields: List[ExtractedFieldSchema] = []
    error: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    service: str
    paddleocr_loaded: bool
