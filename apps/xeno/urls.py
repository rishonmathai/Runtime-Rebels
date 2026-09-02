from django.urls import path
from .views import XenoChatView, XenoChatHistoryView

urlpatterns = [
    path('', XenoChatView.as_view(), name='xeno-chat-root'),
    path('chat/', XenoChatView.as_view(), name='xeno-chat'),
    path('ask/', XenoChatView.as_view(), name='xeno-ask'),
    path('chat/history/', XenoChatHistoryView.as_view(), name='xeno-chat-history'),
]
