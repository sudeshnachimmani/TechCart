
from django.shortcuts import render, redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .forms import RegisterForm


def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
    else:
        form = AuthenticationForm()

    # Apply Bootstrap styling to login fields
    form.fields["username"].widget.attrs.update({
        "class": "form-control",
        "placeholder": "Enter username"
    })

    form.fields["password"].widget.attrs.update({
        "class": "form-control",
        "placeholder": "Enter password"
    })

    if request.method == "POST":
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")

    return render(request, "login.html", {"form": form})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


@require_POST
def user_logout(request):
    logout(request)
    return redirect("home")


@login_required
def profile(request):
    return render(request, "profile.html")
