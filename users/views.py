from django.shortcuts import render,redirect
from django.contrib.auth import login
from .forms import ResidentRegistrationForm

# Create your views here.
def resident_register(request):
    if request.method == 'POST':
        form = ResidentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')  # Log the user in after registration
            return redirect('resident-dashboard')  # Replace with your desired redirect URL
    else:
        form = ResidentRegistrationForm()

    return render(request, 'dashboard/resident_register.html', {'form': form})
