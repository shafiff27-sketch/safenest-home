from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django import forms
from .models import UserProfile
import re

class CustomUserCreationForm(UserCreationForm):
    """Custom user creation form with email validation"""
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if len(username) < 3:
            raise forms.ValidationError('Username must be at least 3 characters long.')
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise forms.ValidationError('Username can only contain letters, numbers, and underscores.')
        return username


@require_http_methods(["GET", "POST"])
def register(request):
    """User registration with validation"""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
                    # Profile is created automatically via signal
                    login(request, user)
                    messages.success(request, f'Welcome {user.username}! Your account has been created.')
                    return redirect('dashboard:index')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CustomUserCreationForm()

    context = {
        'title': 'Register',
        'form': form,
    }
    return render(request, 'accounts/register.html', context)


@require_http_methods(["GET", "POST"])
def login_view(request):
    """User login with validation"""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        remember_me = request.POST.get('remember_me')

        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
        else:
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)

                # Set session expiry based on remember_me
                if remember_me:
                    request.session.set_expiry(30 * 24 * 60 * 60)  # 30 days
                else:
                    request.session.set_expiry(0)  # Browser session

                next_url = request.GET.get('next', 'dashboard:index')
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')

    context = {
        'title': 'Login',
    }
    return render(request, 'accounts/login.html', context)


@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('dashboard:index')


@login_required(login_url='accounts:login')
def profile_view(request):
    """View user profile"""
    profile = request.user.profile
    context = {
        'title': 'My Profile',
        'profile': profile,
    }
    return render(request, 'accounts/profile.html', context)


@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    """Edit user profile"""
    profile = request.user.profile

    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Update user info
                request.user.first_name = request.POST.get('first_name', '')
                request.user.last_name = request.POST.get('last_name', '')
                request.user.email = request.POST.get('email', '')
                request.user.save()

                # Update profile info
                profile.phone = request.POST.get('phone', '')
                profile.address = request.POST.get('address', '')
                profile.city = request.POST.get('city', '')
                profile.country = request.POST.get('country', '')
                profile.role = request.POST.get('role', 'homeowner')
                profile.theme = request.POST.get('theme', 'dark')

                if 'avatar' in request.FILES:
                    profile.avatar = request.FILES['avatar']

                profile.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('accounts:profile')
        except Exception as e:
            messages.error(request, f'Error updating profile: {str(e)}')

    context = {
        'title': 'Edit Profile',
        'profile': profile,
    }
    return render(request, 'accounts/edit_profile.html', context)
