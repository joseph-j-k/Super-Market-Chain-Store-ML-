from django.urls import path
from . import views

app_name = "guestapp"

urlpatterns = [
    # Registration
    path('register/', views.register, name='register'),
    path('get_places/', views.get_places, name='get_places'),
    
    # Login
    path('login/', views.login, name='login'),

    # AJAX endpoints for live validation and dynamic login
    path('validate-email/', views.validate_email, name='validate_email'),
    path('validate-password/', views.validate_password, name='validate_password'),
    path('ajax-login/', views.ajax_login, name='ajax_login'),
]
