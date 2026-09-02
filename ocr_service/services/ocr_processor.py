import logging
import main

logger = logging.getLogger(__name__)

class OCRProcessor:
    def process_image(self, image_bytes: bytes) -> str:
        if not main.ocr_engine:
            logger.warning("OCR engine not available. Returning empty.")
            return ""
        # Mock processing
        return "MOCKED IMAGE TEXT"
        
    def process_pdf(self, pdf_bytes: bytes) -> str:
        if not main.ocr_engine:
            return ""
        return "MOCKED PDF TEXT"
