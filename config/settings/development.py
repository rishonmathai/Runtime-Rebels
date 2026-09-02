from .base import *

DEBUG = True
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
INSTALLED_APPS += ['django_extensions']
CORS_ALLOW_ALL_ORIGINS = True  # Dev only
