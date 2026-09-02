
from .models import AuditLog

class AuditService:
    @staticmethod
    def log(actor, event_name, module, status, **kwargs):
        AuditLog.objects.create(actor=actor, event_name=event_name, module=module, status=status, **kwargs)
    
    @staticmethod
    def log_auth_event(actor, event_name, status, **kwargs):
        AuditService.log(actor, event_name, 'AUTHENTICATION', status, **kwargs)

    @staticmethod
    def log_document_event(actor, event_name, status, **kwargs):
        AuditService.log(actor, event_name, 'DOCUMENTS', status, **kwargs)

    @staticmethod
    def log_verification_event(actor, event_name, status, **kwargs):
        AuditService.log(actor, event_name, 'VALIDATION', status, **kwargs)

    @staticmethod
    def log_admin_event(actor, event_name, status, **kwargs):
        AuditService.log(actor, event_name, 'SYSTEM', status, **kwargs)
