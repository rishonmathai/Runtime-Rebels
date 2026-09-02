from rest_framework.test import APITestCase
from rest_framework import status
from apps.accounts.models import User
from apps.documents.models import Document, DocumentCategory, DocumentType

class DocumentAPITests(APITestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(
            username="doccitizen",
            email="doccitizen@example.com",
            password="Password123!",
            role=User.Role.CITIZEN
        )
        login_res = self.client.post("/api/v1/auth/login/", {
            "email": "doccitizen@example.com",
            "password": "Password123!"
        })
        self.token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

        self.cat = DocumentCategory.objects.create(name="Identity")
        self.dtype = DocumentType.objects.create(category=self.cat, name="Passport")

    def test_list_documents(self):
        response = self.client.get("/api/v1/documents/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)

    def test_add_missing_field(self):
        doc = Document.objects.create(
            owner=self.citizen,
            original_filename="doc.pdf",
            stored_file_key="key",
            mime_type="application/pdf",
            file_size=100
        )
        data = {
            "field_name": "Invoice Number",
            "field_value": "WMT-2026-00129"
        }
        response = self.client.post(f"/api/v1/documents/{doc.id}/fields/add/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(doc.extracted_fields.count(), 1)
        self.assertEqual(doc.extracted_fields.first().source.lower(), "manual")

    def test_create_share_link(self):
        doc = Document.objects.create(
            owner=self.citizen,
            original_filename="doc.pdf",
            stored_file_key="key",
            mime_type="application/pdf",
            file_size=100
        )
        response = self.client.post("/api/v1/share-links/", {
            "document_id": str(doc.id),
            "expires_in_hours": 48
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", response.data)
