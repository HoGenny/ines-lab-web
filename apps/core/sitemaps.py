from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.news.models import Post
from apps.research.models import Project


class StaticSitemap(Sitemap):
    def items(self):
        return ["home", "about", "people:list", "people:professor", "research:index",
                "publications:list", "news:list", "gallery"]

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    def items(self):
        return Project.objects.all()


class PostSitemap(Sitemap):
    def items(self):
        return Post.objects.filter(published=True)

    def lastmod(self, obj):
        return obj.updated_at


sitemaps = {"static": StaticSitemap, "projects": ProjectSitemap, "news": PostSitemap}
