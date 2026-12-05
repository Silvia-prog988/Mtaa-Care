from django.urls import path
from .views import ReportCreateView,ResidentReportListView,ResidentReportDetailView, ReportStatusUpdateView,ReportAssignmentView, TeamAssignedReportsView

urlpatterns = [
    path('create/', ReportCreateView.as_view(), name='report-create'),
    path('my-reports/', ResidentReportListView.as_view(), name='my-reports'),
    path('<int:pk>/status/', ReportStatusUpdateView.as_view(), name='report-status-update'),
    path('<int:pk>/', ResidentReportDetailView.as_view(), name='my-report-detail'),
    path('<int:pk>/assign/', ReportAssignmentView.as_view(), name='report-assign'),
    path('team/my-reports/', TeamAssignedReportsView.as_view(), name='team-assigned-reports'),
]
