from fastapi import APIRouter, Depends, HTTPException, Header
import logging
from schemas.ocr_schemas import HealthResponse, OCRRequest, OCRResponse
from services.ocr_processor import OCRProcessor
from services.field_extractor import FieldExtractor
from core.security import verify_internal_key

router = APIRouter()
logger = logging.getLogger(__name__)

ocr_processor = OCRProcessor()
field_extractor = FieldExtractor()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    import main
    return HealthResponse(
        status="healthy",
        service="ocr",
        paddleocr_loaded=main.ocr_engine is not None
    )

@router.post("/ocr/process", response_model=OCRResponse, dependencies=[Depends(verify_internal_key)])
async def process_ocr(request: OCRRequest):
    try:
        # In a real scenario, we'd download the file from MinIO using request.file_key
        # Here we mock it for simplicity
        raw_text = "MOCK RAW TEXT" # Mocking extraction
        extracted_fields = field_extractor.extract_fields(raw_text, request.doc_type)
        
        return OCRResponse(
            success=True,
            raw_text=raw_text,
            extracted_fields=extracted_fields
        )
    except Exception as e:
        logger.error(f"OCR processing failed: {e}")
        return OCRResponse(success=False, raw_text="", extracted_fields=[], error=str(e))
