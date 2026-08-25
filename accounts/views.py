from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import StudentRegisterForm, ProfileEditForm
from .models import StudentProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('materials:dashboard')

    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.first_name}! Your account was created successfully.")
            return redirect('materials:dashboard')
        else:
            messages.error(request, "Please correct the errors highlighted below.")
    else:
        form = StudentRegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'profile': profile})


@login_required
def edit_profile_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors highlighted below.")
    else:
        form = ProfileEditForm(instance=profile, user=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form})
