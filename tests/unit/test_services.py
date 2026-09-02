from django.test import TestCase
from apps.documents.services import ComparisonService, DuplicateDetectionService
from apps.xeno.services import RuleBasedProvider, get_chat_provider
from apps.notifications.services import NotificationService
from apps.audit.services import AuditService
from apps.accounts.models import User

class ServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="serviceuser",
            email="service@example.com",
            password="pass",
            role=User.Role.CITIZEN
        )

    def test_comparison_service_exact_match(self):
        fields1 = {"Full Name": "Alex Johnson", "Date of Birth": "15/08/1995"}
        fields2 = {"Full Name": "Alex Johnson", "Date of Birth": "15/08/1995"}
        service = ComparisonService()
        result = service.compare_field_maps(fields1, fields2)
        self.assertGreaterEqual(result.get("match_score", 0), 90)

    def test_comparison_service_partial_mismatch(self):
        fields1 = {"Full Name": "Alex Johnson", "Date of Birth": "15/08/1995"}
        fields2 = {"Full Name": "Alexander Johnson", "Date of Birth": "15/08/1990"}
        service = ComparisonService()
        result = service.compare_field_maps(fields1, fields2)
        self.assertTrue(len(result.get("differences", [])) > 0)

    def test_xeno_rule_based_chat(self):
        provider = RuleBasedProvider()
        res_upload = provider.get_response("How do I upload a document?")
        self.assertEqual(res_upload["type"], "help")
        self.assertIn("upload", res_upload["message"].lower())

        res_status = provider.get_response("What does verification status mean?")
        self.assertIn("verified", res_status["message"].lower())

        res_fallback = provider.get_response("Random unknown query 12345")
        self.assertIn("help", res_fallback["message"].lower())

    def test_notification_service(self):
        notif = NotificationService.create_notification(
            user=self.user,
            event_type="SYSTEM",
            title="System Alert",
            message="Test alert message"
        )
        self.assertEqual(self.user.notifications.count(), 1)
        self.assertEqual(notif.title, "System Alert")
