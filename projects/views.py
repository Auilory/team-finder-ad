from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from constants import STATUS_CLOSED, STATUS_OPEN
from service import get_optimized_projects, paginate_queryset
from .forms import ProjectForm
from .models import Project


def project_list(request):
    queryset = get_optimized_projects().order_by("-created_at")
    page_obj = paginate_queryset(request, queryset)
    context = {
        "projects": page_obj,
        "page_obj": page_obj,
    }
    return render(request, "projects/project_list.html", context)


def project_details(request, project_id):
    project = get_object_or_404(get_optimized_projects(), id=project_id)
    return render(request, "projects/project-details.html", {"project": project})


@login_required
@require_POST
def toggle_favorite(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if favorited := not request.user.favorites.filter(id=project.id).exists():
        request.user.favorites.add(project)
    else:
        request.user.favorites.remove(project)
    return JsonResponse({"status": "ok", "favorited": favorited})


@login_required
@require_POST
def complete_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.owner != request.user or project.status != STATUS_OPEN:
        return JsonResponse({"status": "error"}, status=HTTPStatus.FORBIDDEN)
    project.status = STATUS_CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@login_required
@require_POST
def toggle_participate(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if participant := not project.participants.filter(id=request.user.id).exists():
        project.participants.add(request.user)
    else:
        project.participants.remove(request.user)
    return JsonResponse({"status": "ok", "participant": participant})


@login_required
def favorite_projects(request):
    projects = get_optimized_projects(request.user.favorites.all()).order_by(
        "-created_at"
    )
    return render(
        request,
        "projects/favorite_projects.html",
        {"projects": projects},
    )


@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect(project)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": False},
    )


@login_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.owner != request.user:
        return HttpResponseForbidden()
    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect(project)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": True},
    )
