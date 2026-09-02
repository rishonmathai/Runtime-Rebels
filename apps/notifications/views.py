
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Notification, Reminder
from .serializers import NotificationSerializer, ReminderSerializer, ReminderCreateSerializer

class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        response.data = {
            'unread_count': Notification.objects.filter(user=self.request.user, is_read=False).count(),
            'results': response.data
        }
        return response

class NotificationMarkReadView(APIView):
    def post(self, request, pk):
        Notification.objects.filter(id=pk, user=request.user).update(is_read=True)
        return Response({"message": "Marked as read"})

class NotificationMarkAllReadView(APIView):
    def post(self, request):
        Notification.objects.filter(user=request.user).update(is_read=True)
        return Response({"message": "All marked as read"})

class ReminderListView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ReminderCreateSerializer
        return ReminderSerializer
    def get_queryset(self):
        return Reminder.objects.filter(user=self.request.user)
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        response.data = {
            'stats': {'total': self.get_queryset().count(), 'completed': self.get_queryset().filter(is_completed=True).count()},
            'results': response.data
        }
        return response

class ReminderDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ReminderSerializer
    def get_queryset(self):
        return Reminder.objects.filter(user=self.request.user)
