from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EditProfileForm, LoginForm, RegisterForm
from .models import User


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/project/list/")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                return redirect("/project/list/")
            form.add_error(None, "Неверный имейл или пароль")
    else:
        form = LoginForm()
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("/project/list/")


def users_list(request):
    selected_filter_slug = request.GET.get("filter")
    queryset = User.objects.all()

    if request.user.is_authenticated and selected_filter_slug:
        filter_map = {
            "owners-of-favorite-projects": User.objects.filter(
                owned_projects__in=request.user.favorites.all()
            ),
            "owners-of-participating-projects": User.objects.filter(
                owned_projects__participants=request.user
            ),
            "interested-in-my-projects": User.objects.filter(
                favorites__owner=request.user
            ),
            "participants-of-my-projects": User.objects.filter(
                participated_projects__owner=request.user
            ),
        }
        if selected_filter_slug in filter_map:
            queryset = filter_map[selected_filter_slug].distinct()
        else:
            selected_filter_slug = None
    else:
        selected_filter_slug = None

    queryset = queryset.order_by("id")
    paginator = Paginator(queryset, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "active_filter": selected_filter_slug,
        "query_prefix": f"filter={selected_filter_slug}&" if selected_filter_slug else "",
    }
    return render(request, "users/participants.html", context)


def user_details(request, id):
    user_instance = get_object_or_404(User, id=id)
    return render(request, "users/user-details.html", {"user": user_instance})


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = EditProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect(f"/users/{request.user.id}/")
    else:
        form = EditProfileForm(instance=request.user)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect(f"/users/{request.user.id}/")
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, "users/change_password.html", {"form": form})
