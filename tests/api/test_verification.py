from rest_framework.test import APITestCase
from rest_framework import status
from apps.accounts.models import User
from apps.documents.models import Document
from apps.organizations.models import Organization, OrganizationMembership

class VerificationAPITests(APITestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="Enterprise Org")
        self.verifier = User.objects.create_user(
            username="verifier",
            email="verifier@org.com",
            password="Password123!",
            role=User.Role.ENTERPRISE
        )
        OrganizationMembership.objects.create(
            organization=self.org,
            user=self.verifier,
            role=OrganizationMembership.MemberRole.VERIFIER
        )
        self.citizen = User.objects.create_user(
            username="citizen",
            email="citizen@test.com",
            password="Password123!",
            role=User.Role.CITIZEN
        )
        self.doc = Document.objects.create(
            owner=self.citizen,
            organization=self.org,
            original_filename="degree.pdf",
            stored_file_key="key",
            mime_type="application/pdf",
            file_size=100,
            status="REVIEW_NEEDED"
        )

    def test_verify_document_action(self):
        login_res = self.client.post("/api/v1/auth/login/", {
            "email": "verifier@org.com",
            "password": "Password123!"
        })
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")

        response = self.client.post(f"/api/v1/verification/{self.doc.id}/action/", {
            "new_status": "VERIFIED",
            "comment": "All credentials and marks verified successfully."
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.doc.refresh_from_db()
        self.assertEqual(self.doc.status, "VERIFIED")
