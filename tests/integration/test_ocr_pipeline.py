from unittest.mock import patch, MagicMock
from django.test import TestCase
from apps.accounts.models import User
from apps.documents.models import Document, ExtractedField
from apps.documents.tasks import process_document_ocr

class OCRPipelineIntegrationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="pipelinetest",
            email="pipeline@test.com",
            password="pass",
            role=User.Role.CITIZEN
        )
        self.doc = Document.objects.create(
            owner=self.user,
            original_filename="aadhaar.png",
            stored_file_key="documents/aadhaar.png",
            mime_type="image/png",
            file_size=50000,
            status="UPLOADED"
        )

    @patch("apps.documents.services.OCRClientService.process_document")
    def test_ocr_celery_task_success(self, mock_ocr):
        mock_ocr.return_value = {
            "document_id": str(self.doc.id),
            "raw_text": "Government of India Aadhaar 8912 3456 7890 Name: Alex Johnson DOB: 15/08/1995",
            "extracted_fields": [
                {"field_name": "Full Name", "field_value": "Alex Johnson", "confidence": 0.98},
                {"field_name": "Aadhaar Number", "field_value": "8912 3456 7890", "confidence": 0.99},
                {"field_name": "Date of Birth", "field_value": "15/08/1995", "confidence": 0.97},
            ],
            "processing_time_ms": 1450
        }

        process_document_ocr(str(self.doc.id))
        self.doc.refresh_from_db()

        self.assertEqual(self.doc.status, "REVIEW_NEEDED")
        self.assertEqual(self.doc.extracted_fields.count(), 3)
        self.assertEqual(self.user.notifications.count(), 1)
