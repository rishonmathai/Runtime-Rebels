
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import VerificationAction, Application, HITLQueueItem, ValidationResult
from .serializers import VerificationActionSerializer, ApplicationSerializer, HITLQueueItemSerializer, ValidationResultSerializer
from apps.common.permissions import IsAdmin, IsEnterprise, IsCitizen

class VerifyDocumentView(APIView):
    def post(self, request, pk):
        from apps.documents.models import Document
        from django.shortcuts import get_object_or_404
        doc = get_object_or_404(Document, pk=pk)
        new_status = request.data.get('new_status', 'VERIFIED')
        comment = request.data.get('comment', '')
        prev_status = doc.status
        doc.status = new_status
        doc.save(update_fields=['status'])
        
        actor = request.user if request.user.is_authenticated else None
        if actor:
            VerificationAction.objects.create(
                document=doc,
                actor=actor,
                previous_status=prev_status,
                new_status=new_status,
                comment=comment
            )
        return Response({
            "message": f"Document status updated to {new_status}",
            "status": new_status
        })

class VerificationHistoryView(generics.ListAPIView):
    serializer_class = VerificationActionSerializer
    def get_queryset(self):
        return VerificationAction.objects.filter(document_id=self.kwargs['pk'])

class ReviewQueueView(generics.ListAPIView):
    serializer_class = HITLQueueItemSerializer
    def get_queryset(self):
        return HITLQueueItem.objects.filter(status='PENDING')

class AdminApplicationListView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAdmin]
    queryset = Application.objects.all()

class AdminApplicationActionView(APIView):
    permission_classes = [IsAdmin]
    def post(self, request, pk):
        return Response({"message": "Application updated"})

class AdminHITLQueueView(generics.ListAPIView):
    serializer_class = HITLQueueItemSerializer
    permission_classes = [IsAdmin]
    queryset = HITLQueueItem.objects.all()

class AdminHITLQueueDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = HITLQueueItemSerializer
    permission_classes = [IsAdmin]
    queryset = HITLQueueItem.objects.all()

class AdminValidationDashboardView(APIView):
    permission_classes = [IsAdmin]
    def get(self, request):
        return Response({"stats": "dashboard stats"})
