
from .models import Notification

class NotificationService:
    @staticmethod
    def create_notification(user, event_type, title, message, related_document=None, link=""):
        return Notification.objects.create(
            user=user, event_type=event_type, title=title, message=message,
            related_document=related_document, link=link
        )
