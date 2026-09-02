from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, UserSettings

@receiver(post_save, sender=User)
def create_user_settings(sender, instance, created, **kwargs):
    if created:
        UserSettings.objects.create(
            user=instance,
            notifications={'doc_alerts': True, 'verification_updates': True, 'reminders': True, 'email': False},
            security={'login_alerts': False, 'two_factor': False},
            ai_settings={'enabled': True, 'suggestions': True, 'explain_results': True},
            document_prefs={'auto_processing': True, 'duplicate_detection': True, 'high_confidence_only': False},
            sharing={'share_updates': False, 'allow_shared_links': True},
        )
