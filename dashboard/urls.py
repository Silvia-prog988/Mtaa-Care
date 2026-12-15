
from django.urls import path
from . import views


urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Administrator authentication
    path('administrator/login/', views.admin_login, name='admin-login'),
    path('api/admin/login/', views.admin_login_api, name='admin-login-api'),

    # Administrator dashboard
    path('dashboard/admin/', views.admin_dashboard, name='admin-dashboard'),
    path('dashboard/assign-report/<int:pk>/', views.assign_report, name='assign-report'),
    path('api/admin/dashboard/', views.admin_dashboard_api, name='admin-dashboard-api'),

    # Administrator API actions
    path('api/admin/assign-report/<int:pk>/', views.admin_assign_report_api, name='admin-assign-report-api'),
    path('api/admin/teams/create/', views.admin_create_team_api, name='admin-create-team-api'),
    path('api/admin/teams/<int:pk>/deactivate/', views.admin_deactivate_team_api, name='admin-deactivate-team-api'),

    # Response team
    path('team/', views.team_dashboard, name='team-dashboard'),
    path('team/login/', views.team_login, name='team-login'),
    path('team/report/<int:pk>/update/', views.update_team_report, name='update-team-report'),
    path('api/team/login/', views.team_login_api, name='team-login-api'),

    # Resident
    path('resident/home/', views.resident_home, name='resident-home'),
    path('resident/', views.resident_dashboard, name='resident-dashboard'),
    path('resident/login/', views.resident_login, name='resident-login'),
    path('resident/submit/', views.submit_report, name='submit-report'),
    path('api/resident/login/', views.resident_login_api, name='resident-login-api'),

    # React resident report submission
    path(
        'api/resident/reports/submit/',
        views.resident_report_submit_api,
        name='resident-report-submit-api'
    ),

    # Location dropdowns
    path('locations/constituencies/', views.get_constituencies, name='get-constituencies'),
    path('locations/wards/', views.get_wards, name='get-wards'),

    # Logout
    path('logout/', views.user_logout, name='user-logout'),

    # Admin report details and activity
    path('api/admin/reports/<int:pk>/', views.admin_report_detail_api, name='admin-report-detail-api'),
    path('api/admin/reports/<int:pk>/activity/', views.admin_report_activity_api, name='admin-report-activity-api'),

    # Admin team performance
    path('api/admin/team-performance/', views.admin_team_performance_api, name='admin-team-performance-api'),

    # Export reports
    path('api/admin/reports/export/', views.admin_export_reports_api, name='admin-export-reports-api'),

    # Admin notifications
    path('api/admin/notifications/', views.admin_notifications_api, name='admin-notifications-api'),
]
