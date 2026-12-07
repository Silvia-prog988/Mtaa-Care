from django.urls import path
from . import views

urlpatterns = [
    path('administrator/login/', views.admin_login, name='admin-login'),
    path('', views.home, name='home'),
    path('resident/home/', views.resident_home, name='resident-home'),
    path('dashboard/admin/', views.admin_dashboard, name='admin-dashboard'),
    path('dashboard/assign-report/<int:pk>/', views.assign_report, name='assign-report'),
    path('team/', views.team_dashboard, name='team-dashboard'),
    path('team/login/', views.team_login, name='team-login'),
    path('team/report/<int:pk>/update/', views.update_team_report, name='update-team-report'),
    path('resident/', views.resident_dashboard, name='resident-dashboard'),
    path('resident/login/', views.resident_login, name='resident-login'),
    path('logout/', views.user_logout, name='user-logout'),
    path('resident/submit/', views.submit_report, name='submit-report'),
    path('locations/constituencies/', views.get_constituencies, name='get-constituencies'),
    path('locations/wards/', views.get_wards, name='get-wards'),
]