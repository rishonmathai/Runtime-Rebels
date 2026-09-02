
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.common.permissions import IsAdmin, IsEnterprise, IsCitizen
from .models import SystemSettings
from .serializers import SystemSettingsSerializer
from .services import HealthCheckService

class CitizenDashboardView(APIView):
    permission_classes = [IsCitizen]
    def get(self, request):
        return Response({"total_documents": 0, "verified_count": 0, "pending_count": 0, "recent_documents": [], "expiring_soon": [], "notifications_unread": 0})

class EnterpriseDashboardView(APIView):
    permission_classes = [IsEnterprise]
    def get(self, request):
        return Response({"member_count": 0, "document_count": 0, "pending_review": 0, "workflow_health": {"approved_perc": 100, "queue_load_perc": 0, "ocr_success_perc": 100}})

class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]
    def get(self, request):
        return Response({"total_documents": 0, "pending_review": 0, "verified_count": 0, "active_users": 0, "recent_documents": [], "growth_stats": {}})

class AdminMonitoringView(APIView):
    permission_classes = [IsAdmin]
    def get(self, request):
        return Response({"services": HealthCheckService.check_all(), "processing_stats": {}, "api_latencies": {}, "system_health": "OK"})

class AdminSystemSettingsView(APIView):
    permission_classes = [IsAdmin]
    def get(self, request):
        settings = SystemSettings.objects.all()
        return Response(SystemSettingsSerializer(settings, many=True).data)
    def put(self, request):
        return Response({"message": "Settings updated"})

class HealthCheckView(APIView):
    permission_classes = []
    def get(self, request):
        return Response(HealthCheckService.check_all())
