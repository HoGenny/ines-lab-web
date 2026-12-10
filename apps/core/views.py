from django.http import HttpResponse
from django.shortcuts import render

from apps.news.models import Post
from apps.publications.models import Publication
from apps.research.models import Project


def home(request):
    projects = Project.objects.select_related("agency")
    ongoing = list(projects.ongoing()[:3])
    latest_projects = ongoing + list(projects.exclude(pk__in=[p.pk for p in ongoing])[: 3 - len(ongoing)])
    notices = Post.objects.filter(published=True, kind=Post.Kind.NOTICE)
    context = {
        "counts": {
            "projects": projects.count(),
            "publications": Publication.objects.count(),
            "notices": notices.count(),
        },
        "latest_projects": latest_projects,
        "latest_publications": Publication.objects.all()[:4],
        "latest_notices": notices[:4],
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")


def contact(request):
    return render(request, "core/contact.html")


def health(request):
    return HttpResponse("ok", content_type="text/plain")


def robots(request):
    lines = ["User-agent: *", "Disallow: /admin/", f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")
