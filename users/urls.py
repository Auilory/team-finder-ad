from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("list/", views.users_list, name="list"),
    path("<int:user_id>/", views.user_details, name="details"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("edit_profile/", views.edit_profile, name="edit_profile_underscore"),
    path("change_password/", views.change_password, name="change_password"),
    path("change-password/", views.change_password, name="change_password_hyphen"),
]
