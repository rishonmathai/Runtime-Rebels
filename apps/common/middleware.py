import logging
from django.utils.deprecation import MiddlewareMixin
from django.apps import apps

logger = logging.getLogger(__name__)

class AuditLogMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        if request.path.startswith('/api/') and request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            try:
                AuditLog = apps.get_model('audit', 'AuditLog')
                user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
                ip_address = request.META.get('REMOTE_ADDR')
                
                AuditLog.objects.create(
                    actor=user,
                    event_name=f"API_{request.method}",
                    module="API",
                    target_resource=request.path[:255],
                    ip_address=ip_address,
                    status="SUCCESS" if response.status_code < 400 else "FAILED",
                    description=f"{request.method} {request.path} returned {response.status_code}"
                )
            except LookupError:
                pass
            except Exception as e:
                logger.debug(f"Audit log skipped: {e}")
        return response
