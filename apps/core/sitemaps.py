from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.news.models import Post
from apps.research.models import Project


class StaticSitemap(Sitemap):
    def items(self):
        return ["home", "about", "contact", "members", "publication_list", "project_list",
                "notice_list", "award_list", "gallery"]

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    def items(self):
        return Project.objects.all()


class NoticeSitemap(Sitemap):
    def items(self):
        return Post.objects.filter(published=True, kind=Post.Kind.NOTICE)

    def lastmod(self, obj):
        return obj.updated_at


sitemaps = {"static": StaticSitemap, "projects": ProjectSitemap, "notices": NoticeSitemap}
