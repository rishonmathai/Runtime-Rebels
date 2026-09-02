from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.accounts.urls_auth')),
    path('api/v1/users/', include('apps.accounts.urls_users')),
    path('api/v1/organizations/', include('apps.organizations.urls')),
    path('api/v1/documents/', include('apps.documents.urls_documents')),
    path('api/v1/document-comparisons/', include('apps.documents.urls_comparisons')),
    path('api/v1/share-links/', include('apps.documents.urls_shares')),
    path('api/v1/verification/', include('apps.verification.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/audit-logs/', include('apps.audit.urls')),
    path('api/v1/dashboard/', include('apps.dashboard.urls')),
    path('api/v1/admin/users/', include('apps.accounts.urls_admin')),
    path('api/v1/admin/enterprises/', include('apps.organizations.urls_admin')),
    path('api/v1/admin/documents/', include('apps.documents.urls_admin')),
    path('api/v1/admin/verification/', include('apps.verification.urls_admin')),
    path('api/v1/admin/', include('apps.dashboard.urls_admin')),
    path('api/v1/xeno/', include('apps.xeno.urls')),
    path('api/v1/health/', include('apps.dashboard.urls_health')),
    # API docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
