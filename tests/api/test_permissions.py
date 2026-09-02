from rest_framework.test import APITestCase
from rest_framework import status
from apps.accounts.models import User
from apps.documents.models import Document

class PermissionTests(APITestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(
            username="citizen1",
            email="citizen1@example.com",
            password="Password123!",
            role=User.Role.CITIZEN
        )
        self.other_citizen = User.objects.create_user(
            username="citizen2",
            email="citizen2@example.com",
            password="Password123!",
            role=User.Role.CITIZEN
        )
        self.admin = User.objects.create_user(
            username="adminuser",
            email="admin@example.com",
            password="Password123!",
            role=User.Role.ADMIN
        )

    def test_citizen_cannot_access_admin_dashboard(self):
        login_res = self.client.post("/api/v1/auth/login/", {
            "email": "citizen1@example.com",
            "password": "Password123!"
        })
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
        response = self.client.get("/api/v1/admin/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_citizen_cannot_view_others_documents(self):
        other_doc = Document.objects.create(
            owner=self.other_citizen,
            original_filename="secret.pdf",
            stored_file_key="key",
            mime_type="application/pdf",
            file_size=100
        )
        login_res = self.client.post("/api/v1/auth/login/", {
            "email": "citizen1@example.com",
            "password": "Password123!"
        })
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
        response = self.client.get(f"/api/v1/documents/{other_doc.id}/")
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])
