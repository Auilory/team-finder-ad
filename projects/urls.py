from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("list/", views.project_list, name="list"),
    path("favorites/", views.favorite_projects, name="favorites"),
    path("create-project/", views.create_project, name="create_project"),
    path("<int:id>/", views.project_details, name="details"),
    path("<int:id>/edit/", views.edit_project, name="edit_project"),
    path("<int:id>/toggle-favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("<int:id>/complete/", views.complete_project, name="complete_project"),
    path(
        "<int:id>/toggle-participate/",
        views.toggle_participate,
        name="toggle_participate",
    ),
]
