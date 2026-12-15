
from django.urls import path
from . import views

urlpatterns = [
    path(
        'resident/register/',
        views.resident_register,
        name='resident-register'
    ),
    path(
        'api/resident/register/',
        views.resident_register_api,
        name='resident-register-api'
    ),

path(
    'api/resident/profile/',
      views.resident_profile_api,
        name='resident-profile-api'
        ),
]        