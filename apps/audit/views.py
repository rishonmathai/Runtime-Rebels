
from rest_framework import generics
from rest_framework.views import APIView
from django.http import StreamingHttpResponse
from .models import AuditLog
from .serializers import AuditLogListSerializer, AuditLogDetailSerializer
from apps.common.permissions import IsAdmin
from .filters import AuditLogFilter
import csv

class Echo:
    def write(self, value): return value

class AuditLogListView(generics.ListAPIView):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogListSerializer
    permission_classes = [IsAdmin]
    filterset_class = AuditLogFilter
    search_fields = ['event_name', 'description', 'target_resource']

class AuditLogDetailView(generics.RetrieveAPIView):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogDetailSerializer
    permission_classes = [IsAdmin]

class AuditLogExportView(APIView):
    permission_classes = [IsAdmin]
    def get(self, request):
        logs = AuditLog.objects.all().values_list('created_at', 'actor__email', 'event_name', 'module', 'status')
        pseudo_buffer = Echo()
        writer = csv.writer(pseudo_buffer)
        def generate():
            yield writer.writerow(['Timestamp', 'Actor', 'Event Name', 'Module', 'Status'])
            for log in logs:
                yield writer.writerow(log)
        response = StreamingHttpResponse(generate(), content_type="text/csv")
        response['Content-Disposition'] = 'attachment; filename="audit_logs.csv"'
        return response
