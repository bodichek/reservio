from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Hlavní aplikace – reservations
    path('', include('reservations.urls')),
]
