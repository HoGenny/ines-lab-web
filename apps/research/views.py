from django.shortcuts import get_object_or_404, render

from apps.core.models import Team

from .models import Project, ResearchArea


def index(request):
    team = request.GET.get("team", "")
    status = request.GET.get("status", "")
    projects = Project.objects.select_related("agency").prefetch_related("areas")
    areas = ResearchArea.objects.all()
    if team in Team.values:
        projects = projects.filter(team=team)
        areas = areas.filter(team=team)
    if status == "ongoing":
        projects = projects.ongoing()
    elif status == "finished":
        projects = projects.finished()
    context = {
        "areas": areas,
        "projects": projects,
        "team": team,
        "status": status,
        "teams": Team.choices,
    }
    return render(request, "research/index.html", context)


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related("agency", "lead").prefetch_related("members", "areas", "images"),
        slug=slug,
    )
    return render(
        request,
        "research/project.html",
        {"project": project, "publications": project.publications.all()},
    )
