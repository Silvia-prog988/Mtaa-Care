
import csv

from datetime import timedelta

from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.views.decorators.csrf import ensure_csrf_cookie

from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes,
    parser_classes,
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from rest_framework.parsers import MultiPartParser, FormParser

from reports.models import (
    County,
    Constituency,
    Report,
    ReportUpdate,
    Ward,
)
from reports.forms import ReportForm


# =========================
# GENERAL
# =========================

def home(request):
    return redirect('resident-login')


def resident_home(request):
    return render(request, 'dashboard/resident_home.html')


# =========================
# RESPONSE TEAM
# =========================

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

        allowed_statuses = ['IN_PROGRESS', 'RESOLVED']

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


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def team_login_api(request):
    User = get_user_model()

    identifier = request.data.get('identifier', '').strip()
    password = request.data.get('password', '')

    if not identifier or not password:
        return JsonResponse({
            'error': 'Enter your email or phone number and password.'
        }, status=400)

    normalized_phone = identifier

    if identifier.startswith('0'):
        normalized_phone = '+254' + identifier[1:]

    team_members = User.objects.filter(
        Q(role='TEAM') &
        (
            Q(username__iexact=identifier) |
            Q(email__iexact=identifier) |
            Q(phone_number=identifier) |
            Q(phone_number=normalized_phone)
        )
    )

    user = None

    for member in team_members:
        user = authenticate(
            request,
            username=member.username,
            password=password
        )

        if user is not None:
            break

    if user is None:
        return JsonResponse({
            'error': 'Invalid team login details.'
        }, status=401)

    login(
        request,
        user,
        backend='django.contrib.auth.backends.ModelBackend'
    )

    return JsonResponse({
        'message': 'Login successful.',
        'full_name': user.full_name
    })


# =========================
# RESIDENT LOGIN
# =========================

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


@ensure_csrf_cookie
@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def resident_login_api(request):
    User = get_user_model()

    identifier = request.data.get('identifier', '').strip()
    password = request.data.get('password', '')

    if not identifier or not password:
        return JsonResponse({
            'error': 'Please enter your email or phone number and password.'
        }, status=400)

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
    )

    user = None

    for user_record in user_records:
        user = authenticate(
            request,
            username=user_record.username,
            password=password
        )

        if user is not None:
            break

    if user is None:
        return JsonResponse({
            'error': 'Invalid email or phone number, or password.'
        }, status=401)

    login(
        request,
        user,
        backend='django.contrib.auth.backends.ModelBackend'
    )

    return JsonResponse({
        'message': 'Login successful.',
        'mtaa_id': user.mtaa_id,
        'full_name': user.full_name
    })


# =========================
# RESIDENT DASHBOARD
# =========================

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


# =========================
# REACT RESIDENT REPORT API
# =========================

@ensure_csrf_cookie
@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def resident_report_submit_api(request):

    if request.user.role != 'RESIDENT':
        return JsonResponse({
            'error': 'Resident access required.'
        }, status=403)

    if request.method == 'GET':
        counties = list(
            County.objects.order_by('name').values('id', 'name')
        )

        return JsonResponse({
            'counties': counties
        })

    form = ReportForm(request.data, request.FILES)

    if form.is_valid():
        report = form.save(commit=False)
        report.resident = request.user
        report.save()
        form.save_m2m()

        return JsonResponse({
            'message': 'Your report was submitted successfully.',
            'report_id': str(report.report_id),
        }, status=201)

    return JsonResponse({
        'errors': form.errors.get_json_data(),
    }, status=400)


# =========================
# LOCATION DATA
# =========================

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


# =========================
# ADMIN LOGIN
# =========================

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


@ensure_csrf_cookie
@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def admin_login_api(request):
    username = request.data.get('username', '').strip()
    password = request.data.get('password', '')

    if not username or not password:
        return JsonResponse({
            'error': 'Please enter your username and password.'
        }, status=400)

    user = authenticate(
        request,
        username=username,
        password=password
    )

    if user is None or user.role != 'ADMIN':
        return JsonResponse({
            'error': 'Invalid username or password, or unauthorized access.'
        }, status=401)

    login(
        request,
        user,
        backend='django.contrib.auth.backends.ModelBackend'
    )

    return JsonResponse({
        'message': 'Login successful.',
        'full_name': user.full_name
    })


# =========================
# ADMIN DASHBOARD
# =========================

@login_required(login_url='admin-login')
def admin_dashboard(request):
    if request.user.role != 'ADMIN':
        return render(request, 'dashboard/access_denied.html')

    total_reports = Report.objects.count()
    submitted_reports = Report.objects.filter(status='SUBMITTED').count()
    reviewing_reports = Report.objects.filter(status='REVIEWING').count()
    assigned_reports = Report.objects.filter(status='ASSIGNED').count()
    in_progress_reports = Report.objects.filter(status='IN_PROGRESS').count()
    resolved_reports = Report.objects.filter(status='RESOLVED').count()
    urgent_reports = Report.objects.filter(priority='URGENT').count()

    selected_county = request.GET.get('county', '')
    selected_category = request.GET.get('category', '')
    selected_priority = request.GET.get('priority', '')

    reports = Report.objects.all()

    if selected_county:
        reports = reports.filter(county=selected_county)

    if selected_category:
        reports = reports.filter(category=selected_category)

    if selected_priority:
        reports = reports.filter(priority=selected_priority)

    recent_reports = (
        reports
        .select_related('resident', 'assigned_to')
        .order_by('-created_at')[:10]
    )

    map_reports = list(
        reports
        .exclude(latitude__isnull=True)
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


# =========================
# ASSIGN REPORT TO TEAM
# =========================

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


# =========================
# ADMIN DASHBOARD API
# =========================

@ensure_csrf_cookie
@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_dashboard_api(request):

    if request.user.role != 'ADMIN':
        return JsonResponse({
            'error': 'Administrator access required.'
        }, status=403)

    User = get_user_model()

    statistics = {
        'total_reports': Report.objects.count(),
        'submitted_reports': Report.objects.filter(status='SUBMITTED').count(),
        'reviewing_reports': Report.objects.filter(status='REVIEWING').count(),
        'assigned_reports': Report.objects.filter(status='ASSIGNED').count(),
        'in_progress_reports': Report.objects.filter(status='IN_PROGRESS').count(),
        'resolved_reports': Report.objects.filter(status='RESOLVED').count(),
        'urgent_reports': Report.objects.filter(priority='URGENT').count(),
    }

    reports = Report.objects.select_related(
        'resident', 'assigned_to'
    ).order_by('-created_at')

    selected_county = request.query_params.get('county', '')
    selected_category = request.query_params.get('category', '')
    selected_priority = request.query_params.get('priority', '')
    search = request.query_params.get('search', '').strip()

    if selected_county:
        reports = reports.filter(county=selected_county)

    if selected_category:
        reports = reports.filter(category=selected_category)

    if selected_priority:
        reports = reports.filter(priority=selected_priority)

    if search:
        reports = reports.filter(
            Q(title__icontains=search) |
            Q(county__icontains=search) |
            Q(resident__full_name__icontains=search) |
            Q(assigned_to__full_name__icontains=search)
        )

    report_data = []

    for report in reports:
        report_data.append({
            'id': report.id,
            'title': report.title,
            'category': report.category,
            'category_display': report.get_category_display(),
            'county': report.county,
            'resident': (
                report.resident.full_name
                if report.resident else 'Not available'
            ),
            'status': report.status,
            'status_display': report.get_status_display(),
            'priority': report.priority,
            'priority_display': report.get_priority_display(),
            'assigned_to': (
                report.assigned_to.full_name
                if report.assigned_to else None
            ),
            'assigned_to_id': report.assigned_to_id,
            'created_at': report.created_at,
        })

    map_reports = list(
        reports
        .exclude(latitude__isnull=True)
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

    teams = list(
        User.objects.filter(
            role='TEAM',
            is_active=True
        ).order_by('full_name').values(
            'id',
            'username',
            'full_name',
        )
    )

    counties = list(
        County.objects.order_by('name').values_list(
            'name', flat=True
        )
    )

    return JsonResponse({
        'administrator': request.user.full_name,
        'statistics': statistics,
        'reports': report_data,
        'map_reports': map_reports,
        'teams': teams,
        'counties': list(counties),
    })


# =========================
# ADMIN REPORT ASSIGNMENT API
# =========================

@api_view(['POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_assign_report_api(request, pk):

    if request.user.role != 'ADMIN':
        return JsonResponse({
            'error': 'Administrator access required.'
        }, status=403)

    report = get_object_or_404(Report, pk=pk)
    team_id = request.data.get('team_id')

    team = get_object_or_404(
        get_user_model(),
        id=team_id,
        role='TEAM',
        is_active=True
    )

    report.assigned_to = team
    report.status = 'ASSIGNED'
    report.save()

    return JsonResponse({
        'message': 'Report assigned successfully.'
    })


# =========================
# CREATE RESPONSE TEAM API
# =========================

@api_view(['POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_create_team_api(request):

    if request.user.role != 'ADMIN':
        return JsonResponse({
            'error': 'Administrator access required.'
        }, status=403)

    User = get_user_model()

    username = request.data.get('username', '').strip()
    full_name = request.data.get('full_name', '').strip()
    email = request.data.get('email', '').strip()
    phone_number = request.data.get('phone_number', '').strip()
    password = request.data.get('password', '')

    if not username or not full_name or not password:
        return JsonResponse({
            'error': 'Full name, username and password are required.'
        }, status=400)

    if len(password) < 8:
        return JsonResponse({
            'error': 'Password must contain at least 8 characters.'
        }, status=400)

    if User.objects.filter(username__iexact=username).exists():
        return JsonResponse({
            'error': 'That username is already in use.'
        }, status=400)

    if email and User.objects.filter(email__iexact=email).exists():
        return JsonResponse({
            'error': 'That email is already in use.'
        }, status=400)

    if phone_number and User.objects.filter(phone_number=phone_number).exists():
        return JsonResponse({
            'error': 'That phone number is already in use.'
        }, status=400)

    team = User.objects.create_user(
        username=username,
        password=password,
        full_name=full_name,
        email=email,
        phone_number=phone_number,
        role='TEAM',
    )

    return JsonResponse({
        'message': 'Response team account created successfully.',
        'team': {
            'id': team.id,
            'username': team.username,
            'full_name': team.full_name,
        }
    }, status=201)


# =========================
# DEACTIVATE RESPONSE TEAM API
# =========================

@api_view(['PATCH'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_deactivate_team_api(request, pk):

    if request.user.role != 'ADMIN':
        return JsonResponse({
            'error': 'Administrator access required.'
        }, status=403)

    team = get_object_or_404(
        get_user_model(),
        pk=pk,
        role='TEAM'
    )

    team.is_active = False
    team.save(update_fields=['is_active'])

    return JsonResponse({
        'message': 'Team account deactivated successfully.'
    })


# =========================
# LOGOUT
# =========================

def user_logout(request):
    logout(request)
    return redirect('resident-login')


# =========================
# ADMIN REPORT DETAILS
# =========================

@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_report_detail_api(request, pk):
    if request.user.role != 'ADMIN':
        return JsonResponse({'error': 'Access denied.'}, status=403)

    report = get_object_or_404(
        Report.objects.select_related('resident', 'assigned_to'),
        pk=pk
    )

    return JsonResponse({
        'id': report.id,
        'report_id': str(report.report_id),
        'title': report.title,
        'category': report.get_category_display(),
        'description': report.description,
        'other_issue': report.other_issue,
        'county': report.county,
        'sub_county': report.sub_county,
        'ward': report.ward,
        'estate': report.estate,
        'latitude': report.latitude,
        'longitude': report.longitude,
        'image': request.build_absolute_uri(report.image.url) if report.image else None,
        'status': report.get_status_display(),
        'priority': report.get_priority_display(),
        'ai_category': report.ai_category,
        'ai_urgency': report.ai_urgency,
        'ai_analysis': report.ai_analysis,
        'resident': report.resident.full_name if report.resident else 'Unknown',
        'resident_phone': report.resident.phone_number if report.resident else '',
        'assigned_to': report.assigned_to.full_name if report.assigned_to else 'Unassigned',
        'created_at': report.created_at.isoformat(),
        'updated_at': report.updated_at.isoformat(),
    })


# =========================
# ADMIN REPORT ACTIVITY
# =========================

@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_report_activity_api(request, pk):
    if request.user.role != 'ADMIN':
        return JsonResponse({'error': 'Access denied.'}, status=403)

    report = get_object_or_404(Report, pk=pk)

    updates = report.updates.select_related(
        'updated_by'
    ).order_by('-created_at')

    activity = [
        {
            'id': update.id,
            'previous_status': update.previous_status,
            'new_status': update.new_status,
            'comment': update.comment,
            'updated_by': (
                update.updated_by.full_name
                if update.updated_by else 'System'
            ),
            'created_at': update.created_at.isoformat(),
        }
        for update in updates
    ]

    return JsonResponse({'activity': activity})


# =========================
# ADMIN TEAM PERFORMANCE
# =========================

@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_team_performance_api(request):
    if request.user.role != 'ADMIN':
        return JsonResponse({'error': 'Access denied.'}, status=403)

    User = get_user_model()

    teams = User.objects.filter(
        role='TEAM'
    ).order_by('full_name')

    performance = []

    for team in teams:
        assigned_reports = Report.objects.filter(
            assigned_to=team
        )

        performance.append({
            'id': team.id,
            'name': team.full_name or team.username,
            'username': team.username,
            'is_active': team.is_active,
            'assigned': assigned_reports.count(),
            'in_progress': assigned_reports.filter(status='IN_PROGRESS').count(),
            'resolved': assigned_reports.filter(status='RESOLVED').count(),
        })

    return JsonResponse({'teams': performance})


# =========================
# EXPORT REPORTS
# =========================

@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_export_reports_api(request):
    if request.user.role != 'ADMIN':
        return JsonResponse({'error': 'Access denied.'}, status=403)

    reports = Report.objects.select_related(
        'resident', 'assigned_to'
    ).order_by('-created_at')

    search = request.GET.get('search', '').strip()
    county = request.GET.get('county', '').strip()
    category = request.GET.get('category', '').strip()
    priority = request.GET.get('priority', '').strip()

    if search:
        reports = reports.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(county__icontains=search)
        )

    if county:
        reports = reports.filter(county=county)

    if category:
        reports = reports.filter(category=category)

    if priority:
        reports = reports.filter(priority=priority)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = (
        'attachment; filename="mtaacare_reports.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Report ID',
        'Title',
        'Category',
        'Description',
        'Resident',
        'County',
        'Sub-county',
        'Ward',
        'Estate',
        'Status',
        'Priority',
        'Assigned Team',
        'AI Category',
        'AI Urgency',
        'AI Analysis',
        'Date Reported',
    ])

    for report in reports:
        writer.writerow([
            report.report_id,
            report.title,
            report.get_category_display(),
            report.description,
            report.resident.full_name if report.resident else 'Unknown',
            report.county,
            report.sub_county,
            report.ward,
            report.estate,
            report.get_status_display(),
            report.get_priority_display(),
            report.assigned_to.full_name if report.assigned_to else 'Unassigned',
            report.ai_category,
            report.ai_urgency,
            report.ai_analysis,
            report.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


# =========================
# ADMIN NOTIFICATIONS
# =========================

@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def admin_notifications_api(request):
    if request.user.role != 'ADMIN':
        return JsonResponse({'error': 'Access denied.'}, status=403)

    since = timezone.now() - timedelta(days=7)

    notifications = []

    recent_reports = Report.objects.filter(
        created_at__gte=since
    ).select_related('resident').order_by('-created_at')[:20]

    for report in recent_reports:
        notifications.append({
            'id': f'report-{report.id}',
            'type': 'new_report',
            'message': f'New report submitted: {report.title}',
            'created_at': report.created_at.isoformat(),
            'report_id': report.id,
        })

    recent_updates = ReportUpdate.objects.filter(
        created_at__gte=since
    ).select_related(
        'report', 'updated_by'
    ).order_by('-created_at')[:20]

    for update in recent_updates:
        notifications.append({
            'id': f'update-{update.id}',
            'type': 'report_update',
            'message': (
                f'{update.report.title} updated to '
                f'{update.new_status}'
            ),
            'created_at': update.created_at.isoformat(),
            'report_id': update.report_id,
        })


    notifications.sort(
        key=lambda item: item['created_at'],
        reverse=True
    )

    return JsonResponse({
        'notifications': notifications[:30],
        'count': len(notifications),
    })
