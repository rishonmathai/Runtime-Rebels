import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router

logger = logging.getLogger(__name__)
ocr_engine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global ocr_engine
    logger.info("Initializing PaddleOCR engine...")
    try:
        from paddleocr import PaddleOCR
        ocr_engine = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False, show_log=False)
        logger.info("PaddleOCR initialized successfully")
    except Exception as e:
        logger.warning(f"PaddleOCR init failed: {e}. OCR will use fallback.")
        ocr_engine = None
    yield
    logger.info("Shutting down OCR service")

app = FastAPI(
    title="Pramaan OCR Service",
    version="1.0.0",
    description="Document OCR extraction service for Pramaan",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)
