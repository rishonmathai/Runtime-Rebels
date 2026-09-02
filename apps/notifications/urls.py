
from django.urls import path
from .views import NotificationListView, NotificationMarkReadView, NotificationMarkAllReadView, ReminderListView, ReminderDetailView

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification-list'),
    path('<uuid:pk>/read/', NotificationMarkReadView.as_view(), name='notification-mark-read'),
    path('read-all/', NotificationMarkAllReadView.as_view(), name='notification-mark-all-read'),
    path('reminders/', ReminderListView.as_view(), name='reminder-list'),
    path('reminders/<uuid:pk>/', ReminderDetailView.as_view(), name='reminder-detail'),
]
