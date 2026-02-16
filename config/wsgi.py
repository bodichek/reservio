import sys
import os
from django.core.wsgi import get_wsgi_application

# Absolutní cesta ke složce projektu
path = '/home/bodichek/reservio'
if path not in sys.path:
    sys.path.append(path)

# Nastavení pro produkci - SECRET_KEY musí být nastaven v PythonAnywhere ENV
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()