"""
Development settings for ELD Log Project.
"""
from .base import *

# Debug mode for development
DEBUG = True

# Development-specific apps
# INSTALLED_APPS += [
#     'django_extensions',
# ]

# Development database (uses configuration from base.py with environment variables)
# DATABASES is configured in base.py based on environment variables

# CORS settings for development
CORS_ALLOW_ALL_ORIGINS = True

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Development logging
LOGGING['loggers']['eld_log_project'] = {
    'handlers': ['console', 'file'],
    'level': 'DEBUG',
    'propagate': False,
}
