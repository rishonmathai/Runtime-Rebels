# PaddleOCR Document Processing Service

The OCR microservice is built using **FastAPI** and **PaddleOCR**.

## Architecture
- Django receives file upload & stores it in MinIO.
- Django enqueues a Celery task.
- Celery task calls the internal OCR endpoint `http://ocr_service:8001/ocr/process`.
- FastAPI service retrieves the file from MinIO, executes PaddleOCR, runs regex field extraction, and returns structured data.

## Running OCR Service Standalone
```powershell
cd ocr_service
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001
```
