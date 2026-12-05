from rest_framework import generics, permissions

from .models import Report
from .serializers import ReportSerializer
from .permissions import CanUpdateReport,IsAdminRole, IsTeamMember
from .serializers import ReportStatusUpdateSerializer
from .serializers import ReportAssignmentSerializer

# View to create a new report
class ReportCreateView(generics.CreateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(resident=self.request.user)

# View to list reports submitted by the logged-in resident
class ResidentReportListView(generics.ListAPIView):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Report.objects.filter(
            resident=self.request.user
        ).order_by('-created_at')
    #individual report detail view for a resident
class ResidentReportDetailView(generics.RetrieveAPIView):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Report.objects.filter(
            resident=self.request.user
        )
class ReportStatusUpdateView(generics.UpdateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportStatusUpdateSerializer
    permission_classes = [CanUpdateReport]

    http_method_names = ['patch', 'put', 'head', 'options']
#allows an administrator to assign a report to a response team member
class ReportAssignmentView(generics.UpdateAPIView):

    queryset = Report.objects.all()
    serializer_class = ReportAssignmentSerializer
    permission_classes = [IsAdminRole]

    http_method_names = ['patch', 'put', 'head', 'options']

#response team only  sees only reports assigned to them 

class TeamAssignedReportsView(generics.ListAPIView):

    serializer_class = ReportSerializer
    permission_classes = [IsTeamMember]

    def get_queryset(self):
        return Report.objects.filter(
            assigned_to=self.request.user
        ).order_by('-created_at')

