from django.views.decorators.http import require_POST
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from reports.models import County,Constituency, Report,ReportUpdate, Ward
from reports.forms import ReportForm
from django.http import JsonResponse
from django.db.models import Count, Q
def home(request):
    return redirect('resident-login')
def resident_home(request):
    return render(request, 'dashboard/resident_home.html')
def team_login(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.role == 'TEAM':
            login(request, user)
            return redirect('team-dashboard')

        return render(request, 'dashboard/team_login.html', {
            'error': 'Invalid username or password, or you are not an authorized team member.'
        })

    return render(request, 'dashboard/team_login.html')


@login_required(login_url='team-login')
def team_dashboard(request):

    if request.user.role != 'TEAM':
        return render(request, 'dashboard/access_denied.html')

    assigned_reports = Report.objects.filter(
        assigned_to=request.user
    )

    status_filters = [
        ('SUBMITTED', 'Submitted'),
        ('REVIEWING', 'Reviewing'),
        ('ASSIGNED', 'Assigned'),
        ('IN_PROGRESS', 'In Progress'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    ]

    priority_filters = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]

    selected_status = request.GET.get('status', '')
    selected_priority = request.GET.get('priority', '')

    valid_statuses = [item[0] for item in status_filters]
    valid_priorities = [item[0] for item in priority_filters]

    if selected_status not in valid_statuses:
        selected_status = ''

    if selected_priority not in valid_priorities:
        selected_priority = ''

    reports = assigned_reports

    if selected_status:
        reports = reports.filter(status=selected_status)

    if selected_priority:
        reports = reports.filter(priority=selected_priority)

    reports = reports.order_by('-created_at')

    status_counts = {
        status: assigned_reports.filter(status=status).count()
        for status, label in status_filters
    }

    priority_counts = {
        priority: assigned_reports.filter(priority=priority).count()
        for priority, label in priority_filters
    }

    context = {
        'reports': reports,
        'status_filters': status_filters,
        'priority_filters': priority_filters,
        'status_counts': status_counts,
        'priority_counts': priority_counts,
        'selected_status': selected_status,
        'selected_priority': selected_priority,
        'total_assigned_reports': assigned_reports.count(),
    }

    return render(
        request,
        'dashboard/team_dashboard.html',
        context
    )

#function allows a response team member to update the status of a report assigned to them
@login_required(login_url='team-login')
def update_team_report(request, pk):

    if request.user.role != 'TEAM':
        return render(request, 'dashboard/access_denied.html')

    report = get_object_or_404(
        Report,
        pk=pk,
        assigned_to=request.user
    )

    if request.method == 'POST':
        new_status = request.POST.get('status')
        comment = request.POST.get('comment', '').strip()

        allowed_statuses = [
            'IN_PROGRESS',
            'RESOLVED',
        ]

        if new_status in allowed_statuses:

            old_status = report.status

            if old_status != new_status:
                report.status = new_status
                report.save()

                latest_update = report.updates.order_by(
                    '-created_at'
                ).first()

                if latest_update:
                    latest_update.updated_by = request.user
                    latest_update.comment = comment
                    latest_update.save()

            return redirect('team-dashboard')

    return render(request, 'dashboard/update_report.html', {
        'report': report,
    })
def resident_login(request):

    User = get_user_model()

    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password')

        normalized_phone = identifier

        if identifier.startswith('0'):
            normalized_phone = '+254' + identifier[1:]

        user_records = User.objects.filter(
            Q(role='RESIDENT') &
            (
                Q(email__iexact=identifier) |
                Q(phone_number=identifier) |
                Q(phone_number=normalized_phone)
            )
        ).order_by('id')

        user = None

        for user_record in user_records:
            user = authenticate(
                request,
                username=user_record.username,
                password=password
            )

            if user is not None:
                break

        if user is not None and user.role == 'RESIDENT':
            login(request, user)
            return redirect('resident-dashboard')

        return render(request, 'dashboard/resident_login.html', {
            'error': 'Invalid email or phone number, or password.'
        })

    return render(request, 'dashboard/resident_login.html')
def user_logout(request):
    logout(request)
    return redirect('resident-login')


@login_required(login_url='resident-login')
def resident_dashboard(request):
    if request.user.role != 'RESIDENT':
        return render(request, 'dashboard/access_denied.html')

    reports = (
        Report.objects
        .filter(resident=request.user)
        .prefetch_related('updates__updated_by')
        .order_by('-created_at')
    )

    unread_update_ids = set()

    for report in reports:
        for update in report.updates.all():
            if not update.is_read:
                unread_update_ids.add(update.id)
                update.is_read = True
                update.save(update_fields=['is_read'])

    context = {
        'reports': reports,
        'unread_update_ids': unread_update_ids,
    }

    return render(
        request,
        'dashboard/resident_dashboard.html',
        context
    )

@login_required(login_url='resident-login')
def submit_report(request):

    if request.user.role != 'RESIDENT':
        return render(request, 'dashboard/access_denied.html')

    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES)

        if form.is_valid():
            report = form.save(commit=False)
            report.resident = request.user
            report.save()

            return redirect('resident-dashboard')

    else:
        form = ReportForm()

    return render(request, 'dashboard/submit_report.html', {
        'form': form,
    })

def get_constituencies(request):
    county_id = request.GET.get('county_id')

    constituencies = Constituency.objects.filter(
        county_id=county_id
    ).order_by('name')

    data = [
        {'id': constituency.id, 'name': constituency.name}
        for constituency in constituencies
    ]

    return JsonResponse(data, safe=False)
def get_wards(request):
    constituency_id = request.GET.get('constituency_id')

    wards = Ward.objects.filter(
        constituency_id=constituency_id
    ).order_by('name')

    data = [
        {'id': ward.id, 'name': ward.name}
        for ward in wards
    ]

    return JsonResponse(data, safe=False)

def admin_login(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.role == 'ADMIN':
            login(request, user)
            return redirect('admin-dashboard')

        return render(request, 'dashboard/admin_login.html', {
            'error': 'Invalid username or password, or you are not an authorized administrator.'
        })

    return render(request, 'dashboard/admin_login.html')

#administrator dashboard view

  
@login_required(login_url='admin-login')
def admin_dashboard(request):

    if request.user.role != 'ADMIN':
        return render(request, 'dashboard/access_denied.html')

    total_reports = Report.objects.count()

    submitted_reports = Report.objects.filter(
        status='SUBMITTED'
    ).count()

    reviewing_reports = Report.objects.filter(
        status='REVIEWING'
    ).count()

    assigned_reports = Report.objects.filter(
        status='ASSIGNED'
    ).count()

    in_progress_reports = Report.objects.filter(
        status='IN_PROGRESS'
    ).count()

    resolved_reports = Report.objects.filter(
        status='RESOLVED'
    ).count()

    urgent_reports = Report.objects.filter(
        priority='URGENT'
    ).count()

    selected_county = request.GET.get('county')
    selected_category = request.GET.get('category')
    selected_priority = request.GET.get('priority')

    reports = Report.objects.all()

    if selected_county:
        reports = reports.filter(county=selected_county)
    if selected_category:
        reports = reports.filter(category=selected_category)
    if selected_priority:
        reports = reports.filter(priority=selected_priority)
    recent_reports = reports.select_related(
        'resident',
        'assigned_to'
    ).order_by('-created_at')[:10]
    map_reports = list(
    reports.exclude(latitude__isnull=True)
    .exclude(longitude__isnull=True)
    .values(
        'title',
        'category',
        'status',
        'priority',
        'latitude',
        'longitude',
    )
)
    teams = get_user_model().objects.filter(
    role='TEAM',
    is_active=True
    ).order_by('full_name')
    context = {
        'teams': teams, 
        'map_reports': map_reports,
        'counties': County.objects.all().order_by('name'),
        'selected_county': selected_county,
        'selected_category': selected_category,
        'selected_priority': selected_priority,
        'total_reports': total_reports,
        'submitted_reports': submitted_reports,
        'reviewing_reports': reviewing_reports,
        'assigned_reports': assigned_reports,
        'in_progress_reports': in_progress_reports,
        'resolved_reports': resolved_reports,
        'urgent_reports': urgent_reports,
        'recent_reports': recent_reports,
    }

    return render(
        request,
        'dashboard/admin_dashboard.html',
        context
    )
#check if user is an administrator,find selected report,find selected team member by id,assign report to team member and update report status to assigned    
@login_required(login_url='admin-login')
def assign_report(request, pk):

    if request.user.role != 'ADMIN':
        return render(request, 'dashboard/access_denied.html')

    if request.method == 'POST':
        report = get_object_or_404(Report, pk=pk)

        team_id = request.POST.get('team_id')

        team = get_object_or_404(
            get_user_model(),
            id=team_id,
            role='TEAM',
            is_active=True
        )

        report.assigned_to = team
        report.status = 'ASSIGNED'
        report.save()

    return redirect('admin-dashboard')

  