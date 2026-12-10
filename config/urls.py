from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.generic import RedirectView

from apps.core import views as core_views
from apps.core.sitemaps import sitemaps
from apps.news import views as news_views


def moved(url):
    """예전 사이트 주소를 새 주소로 영구 이동(301)."""
    return RedirectView.as_view(url=url, permanent=True, query_string=False)


# 예전 사이트(2023~2026) 주소. 외부 링크와 검색 결과가 끊기지 않도록 남겨 둔다.
legacy_urlpatterns = [
    re_path(r"^(?:ai/|hw/)?members/?$", moved("/people/")),
    re_path(r"^(?:ai/|hw/)?advisor/?$", moved("/people/professor/")),
    re_path(r"^(?:ai/|hw/)?projects/(?:\d+/)?$", moved("/research/")),
    re_path(r"^(?:ai/|hw/)?notices?/(?:\d+/)?$", moved("/news/?kind=notice")),
    re_path(r"^(?:ai/|hw/)?awards/?$", moved("/news/?kind=award")),
    re_path(r"^(?:ai/|hw/)gallery/?$", moved("/gallery/")),
    re_path(r"^(?:ai/|hw/)?contact/?$", moved("/about/#contact")),
    re_path(r"^(?:ai|hw)/publications/?$", moved("/publications/")),
    re_path(r"^(?:ai|hw)(?:/.*)?$", moved("/")),
]

urlpatterns = [
    path("", core_views.home, name="home"),
    path("about/", core_views.about, name="about"),
    path("people/", include("apps.people.urls")),
    path("research/", include("apps.research.urls")),
    path("publications/", include("apps.publications.urls")),
    path("news/", include("apps.news.urls")),
    path("gallery/", news_views.gallery, name="gallery"),
    path("health/", core_views.health),
    path("robots.txt", core_views.robots),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("admin/", admin.site.urls),
    *legacy_urlpatterns,
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
