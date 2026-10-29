from django.core.paginator import Paginator

from constants import ITEMS_PER_PAGE
from projects.models import Project


def paginate_queryset(request, queryset, per_page=ITEMS_PER_PAGE):
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get("page"))


def get_optimized_projects(queryset=None):
    if queryset is None:
        queryset = Project.objects.all()
    return queryset.select_related("owner").prefetch_related("participants")
