from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from .forms import ResidentRegistrationForm


def resident_register(request):
    if request.method == 'POST':
        form = ResidentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(
                request,
                user,
                backend='django.contrib.auth.backends.ModelBackend'
            )
            return redirect('resident-dashboard')
    else:
        form = ResidentRegistrationForm()

    return render(
        request,
        'dashboard/resident_register.html',
        {'form': form}
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def resident_register_api(request):
    form = ResidentRegistrationForm(request.data)

    if form.is_valid():
        user = form.save()

        return JsonResponse({
            'message': 'Account created successfully.',
            'mtaa_id': user.mtaa_id,
            'full_name': user.full_name,
        }, status=201)

    return JsonResponse({
        'errors': form.errors
    }, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resident_profile_api(request):
    user = request.user

    if user.role != 'RESIDENT':
        return JsonResponse({'error': 'Access denied.'}, status=403)

    return JsonResponse({
        'full_name': user.full_name,
        'mtaa_id': user.mtaa_id,
    })
