from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.shortcuts import redirect
from django.urls import include, path
from django.views.generic import RedirectView

from apps.core import views as core
from apps.core.sitemaps import sitemaps
from apps.news import views as news
from apps.people import views as people
from apps.publications import views as publications
from apps.research import views as research


def moved(url, query_string=False):
    return RedirectView.as_view(url=url, permanent=True, query_string=query_string)


def moved_publications(request, pub_type, team):
    section = "presentation" if pub_type.upper() == "CONF" else "papers"
    return redirect(f"/publications/?section={section}&team={team}", permanent=True)


def team_urlpatterns(team):
    """예전 팀별 주소(/ai/..., /hw/...)를 통합 페이지로 영구 이동(301)."""
    students = f"/members/?section=students&team={team}"
    return [
        path("advisors/", moved("/members/?section=professor&team=all")),
        path("awards/", moved("/awards/")),
        path("gallery/", moved("/gallery/")),
        path("members/", moved(students)),
        path("members/alumni/", moved(f"/members/?section=alumni&team={team}")),
        path("members/filter/", moved(students)),
        path("notices/", moved("/notices/", query_string=True)),
        path("notices/<int:pk>/", moved("/notices/%(pk)s/")),
        path("projects/", moved(f"/projects/?team={team}")),
        path("projects/<int:pk>/", moved("/projects/%(pk)s/")),
        path("publications/<str:pub_type>/", moved_publications, {"team": team}),
    ]


urlpatterns = [
    path("", core.home, name="home"),
    path("about/", core.about, name="about"),
    path("contact/", core.contact, name="contact"),
    path("members/", people.members, name="members"),
    path("publications/", publications.publication_list, name="publication_list"),
    path("projects/", research.project_list, name="project_list"),
    path("projects/<int:pk>/", research.project_detail, name="project_detail"),
    path("notices/", news.notice_list, name="notice_list"),
    path("notices/<int:pk>/", news.notice_detail, name="notice_detail"),
    path("awards/", news.award_list, name="award_list"),
    path("gallery/", news.gallery, name="gallery"),
    path("ai/", include(team_urlpatterns("ai"))),
    path("hw/", include(team_urlpatterns("hw"))),
    path("health/", core.health),
    path("robots.txt", core.robots),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
