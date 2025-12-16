from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserChangeForm, PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .models import UserProfile
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.contrib import messages
from django.utils import timezone

from .models import UserProfile
from .forms import RegistrationForm, LoginForm
from logs.models import CallLogUpload



from .forms import RegistrationForm, LoginForm
from logs.models import CallLogUpload

@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    return render(
        request,
        "accounts/profile.html",
        {"profile": profile}
    )

from django.contrib.auth import logout
from django.views.decorators.cache import never_cache
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect, render

@login_required
@never_cache
def edit_profile_view(request):
    user = request.user

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if username:
            user.username = username
        if email:
            user.email = email

        user.save()

        if password:
            user.set_password(password)
            user.save()

        # 🔐 LOG USER OUT AFTER UPDATE
        logout(request)

        messages.success(
            request,
            "Profile updated successfully. Please log in again with your new credentials."
        )

        return redirect("login")  # or your custom login URL

    return render(request, "accounts/edit_profile.html")

# User Registration View
def register_view(request):
    if request.user.is_authenticated:
        messages.info(request, "You are already logged in.")
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            messages.success(
                request,
                "Account created successfully. You can now log in."
            )
            return redirect("accounts:login")
        else:
            messages.error(
                request,
                "Registration failed. Please fix the errors below."
            )
    else:
        form = RegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


# User Login View
def login_view(request):
    if request.user.is_authenticated:
        messages.info(request, "You are already logged in.")
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Optional: store last login time
            request.session["last_login_at"] = timezone.now().isoformat()

            messages.success(
                request,
                f"Welcome back, {user.username or user.email}."
            )

            return redirect("accounts:dashboard")
        else:
            messages.error(
                request,
                "Invalid credentials. Please try again."
            )
    else:
        form = LoginForm()

    return render(
        request,
        "login.html",
        {"form": form}
    )



# User Logout View
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("accounts:login")


# User Dashboard View
@login_required
def dashboard_view(request):
    uploads = CallLogUpload.objects.filter(
        uploaded_by=request.user
    ).order_by("-created_at")

    return render(
        request,
        "layouts/logs/upload.html",
        {"uploads": uploads}
    )

