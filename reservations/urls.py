from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    # Domovská stránka
    path('', views.home, name='home'),

    # Uživatelská autentizace
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login_modern.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Rezervační funkce
    path('my-reservations/', views.my_reservations, name='my_reservations'),
    path('make-reservation/', views.make_reservation, name='make_reservation'),
    path('edit-reservation/<int:reservation_id>/', views.edit_reservation, name='edit_reservation'),
    path('cancel-reservation/<int:reservation_id>/', views.cancel_reservation, name='cancel_reservation'),

    # Uživatelský profil
    path('profile/', views.profile, name='profile'),

    # Admin správa
    path('admin-reservations/', views.admin_reservations, name='admin_reservations'),
    path('admin-cancel/<int:reservation_id>/', views.admin_cancel_reservation, name='admin_cancel_reservation'),
    path('admin-courts/', views.admin_courts, name='admin_courts'),
    path('admin-courts/create/', views.admin_court_create, name='admin_court_create'),
    path('admin-courts/<int:court_id>/edit/', views.admin_court_edit, name='admin_court_edit'),
    path('admin-courts/<int:court_id>/delete/', views.admin_court_delete, name='admin_court_delete'),

    # Týdenní kalendář
    path('weekly/', views.weekly_view, name='weekly_view'),

    # Informační stránky
    path('about/', views.about, name='about'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('gdpr/', views.gdpr_info, name='gdpr_info'),

    # API endpointy
    path('check-availability/', views.check_availability, name='check_availability'),
]
