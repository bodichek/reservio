"""
Reservio settings package.

Choose settings module by setting DJANGO_SETTINGS_MODULE environment variable:
- Development: config.settings.development
- Production: config.settings.production
"""
import os

# Default to development settings if not specified
env = os.environ.get('DJANGO_ENV', 'development')

if env == 'production':
    from .production import *
else:
    from .development import *
