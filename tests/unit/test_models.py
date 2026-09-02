import uuid
from datetime import date, timedelta
from django.test import TestCase
from django.utils import timezone
from apps.accounts.models import User, UserSettings
from apps.organizations.models import Organization, OrganizationMembership
from apps.documents.models import DocumentCategory, DocumentType, Document, ExtractedField, ShareLink
from apps.verification.models import VerificationAction, HITLQueueItem
from apps.notifications.models import Notification, Reminder
from apps.audit.models import AuditLog

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testcitizen",
            email="citizen@example.com",
            password="password123",
            role=User.Role.CITIZEN,
            first_name="Test",
            last_name="Citizen"
        )
        self.category = DocumentCategory.objects.create(name="Identity", description="Identity Docs")
        self.doc_type = DocumentType.objects.create(category=self.category, name="Passport")

    def test_user_creation_and_settings_signal(self):
        self.assertEqual(self.user.role, User.Role.CITIZEN)
        self.assertEqual(self.user.email, "citizen@example.com")
        self.assertTrue(hasattr(self.user, 'settings'))
        self.assertEqual(self.user.settings.theme, 'light')

    def test_organization_and_membership(self):
        org = Organization.objects.create(name="Test Org", registration_number="ORG-100")
        membership = OrganizationMembership.objects.create(
            organization=org,
            user=self.user,
            role=OrganizationMembership.MemberRole.ADMIN
        )
        self.assertEqual(org.memberships.count(), 1)
        self.assertEqual(membership.role, "Admin")

    def test_document_creation_and_soft_delete(self):
        doc = Document.objects.create(
            owner=self.user,
            category=self.category,
            document_type=self.doc_type,
            original_filename="passport.pdf",
            stored_file_key="documents/passport.pdf",
            mime_type="application/pdf",
            file_size=10240,
            status="UPLOADED"
        )
        self.assertEqual(Document.objects.count(), 1)
        doc.soft_delete()
        self.assertEqual(Document.objects.count(), 0)
        self.assertEqual(Document.all_objects.count(), 1)
        self.assertTrue(doc.is_deleted)

    def test_extracted_fields(self):
        doc = Document.objects.create(
            owner=self.user,
            original_filename="doc.pdf",
            stored_file_key="key",
            mime_type="application/pdf",
            file_size=100
        )
        field = ExtractedField.objects.create(
            document=doc,
            field_name="Full Name",
            field_value="John Doe",
            confidence_score=0.98,
            source="ocr"
        )
        self.assertEqual(doc.extracted_fields.count(), 1)
        self.assertEqual(field.field_name, "Full Name")

    def test_share_link_validity(self):
        doc = Document.objects.create(
            owner=self.user,
            original_filename="doc.pdf",
            stored_file_key="key",
            mime_type="application/pdf",
            file_size=100
        )
        link = ShareLink.objects.create(
            document=doc,
            created_by=self.user,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        self.assertTrue(link.is_valid)
        self.assertFalse(link.is_expired)
