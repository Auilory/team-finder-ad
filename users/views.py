from django.contrib.auth import (
    authenticate,
    get_user_model,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render

from service import paginate_queryset
from .forms import EditProfileForm, LoginForm, RegisterForm

User = get_user_model()


def register_view(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("projects:list")
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        email = form.cleaned_data["email"]
        password = form.cleaned_data["password"]
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return redirect("projects:list")
        form.add_error(None, "Неверный имейл или пароль")
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:list")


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
    page_obj = paginate_queryset(request, queryset)

    context = {
        "page_obj": page_obj,
        "active_filter": selected_filter_slug,
        "query_prefix": f"filter={selected_filter_slug}&" if selected_filter_slug else "",
    }
    return render(request, "users/participants.html", context)


def user_details(request, user_id):
    user_instance = get_object_or_404(User, id=user_id)
    return render(request, "users/user-details.html", {"user": user_instance})


@login_required
def edit_profile(request):
    form = EditProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )
    if form.is_valid():
        form.save()
        return redirect(request.user)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request):
    form = PasswordChangeForm(user=request.user, data=request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect(request.user)
    return render(request, "users/change_password.html", {"form": form})
