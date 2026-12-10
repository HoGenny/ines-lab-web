from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from apps.core.models import Team

from .models import Project


def project_list(request):
    team = request.GET.get("team", "all")
    if team not in Team.values:
        team = "all"
    projects = Project.objects.select_related("agency")
    if team != "all":
        projects = projects.filter(team=team)
    page = Paginator(projects, 10).get_page(request.GET.get("page"))
    return render(request, "research/project_list.html", {
        "projects": page, "project_count": page.paginator.count, "selected_team": team,
    })


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("agency", "lead").prefetch_related("members", "areas", "images"), pk=pk
    )
    return render(request, "research/project_detail.html", {
        "project": project, "keywords": project.keyword_list, "selected_team": project.team,
        "publications": project.publications.all(),
    })
