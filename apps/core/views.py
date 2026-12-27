from django.db.models import Case, F, IntegerField, Q, When
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from apps.news.models import Post
from apps.people.models import Person
from apps.publications.models import Publication
from apps.research.models import Project


def home(request):
    projects = Project.objects.select_related("agency")
    today = timezone.localdate()
    latest_projects = projects.annotate(
        ongoing=Case(When(Q(end_date__isnull=True) | Q(end_date__gte=today), then=1), default=0,
                     output_field=IntegerField())
    ).order_by("-ongoing", F("end_date").desc(nulls_last=True), "-id")[:5]
    notices = Post.objects.filter(published=True, kind=Post.Kind.NOTICE)
    context = {
        "counts": {
            "projects": projects.count(),
            # Publications > Papers 화면의 건수와 같도록 학회 발표는 세지 않는다.
            "papers": Publication.objects.papers().count(),
            "members": Person.objects.filter(status=Person.Status.CURRENT).count(),
        },
        "latest_projects": latest_projects,
        "latest_publications": Publication.objects.all()[:3],
        "latest_notices": notices.order_by("-date", "-id")[:6],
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
