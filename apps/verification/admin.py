
from django.contrib import admin
from .models import VerificationAction, Application, HITLQueueItem, ValidationResult

admin.site.register(VerificationAction)
admin.site.register(Application)
admin.site.register(HITLQueueItem)
admin.site.register(ValidationResult)
