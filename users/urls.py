
from django.urls import path
from . import views

urlpatterns = [
    path(
        'resident/register/',
        views.resident_register,
        name='resident-register'
    ),
]
