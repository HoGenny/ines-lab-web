from django.http import HttpResponse
from django.shortcuts import render

from apps.news.models import Post
from apps.people.models import Person
from apps.publications.models import Publication
from apps.research.models import Project, ResearchArea


def home(request):
    projects = Project.objects.ongoing().select_related("agency")
    featured = projects.filter(featured=True)
    context = {
        "areas": ResearchArea.objects.all(),
        "projects": (featured if featured.exists() else projects)[:3],
        "posts": Post.objects.filter(published=True).prefetch_related("images")[:3],
        "publications": Publication.objects.all()[:5],
        "stats": {
            "members": Person.objects.filter(status=Person.Status.CURRENT).count(),
            "projects": projects.count(),
            "publications": Publication.objects.count(),
            "alumni": Person.objects.filter(status=Person.Status.ALUMNI).count(),
        },
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html", {"areas": ResearchArea.objects.all()})


def health(request):
    return HttpResponse("ok", content_type="text/plain")


def robots(request):
    lines = ["User-agent: *", "Disallow: /admin/", f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")
