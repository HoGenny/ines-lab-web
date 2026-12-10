from datetime import date, timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.core.validators import image_validators
from apps.news.models import Post
from apps.people.models import Person
from apps.publications.models import Publication
from apps.research.models import Project


class EmptySiteTests(TestCase):
    """내용이 하나도 없어도 모든 페이지가 열려야 한다."""

    def test_pages_open_without_content(self):
        for name in ["home", "about", "people:list", "people:professor", "research:index",
                     "publications:list", "news:list", "gallery"]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_health_robots_sitemap(self):
        self.assertEqual(self.client.get("/health/").content, b"ok")
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /admin/")
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)


class SeededSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_pages_render_with_content(self):
        project = Project.objects.first()
        post = Post.objects.first()
        for url in ["/", "/about/", "/people/", "/people/professor/", "/research/", "/publications/",
                    "/news/", "/gallery/", project.get_absolute_url(), post.get_absolute_url()]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_people_grouped_by_role_and_alumni_separate(self):
        response = self.client.get("/people/")
        labels = [g["label"] for g in response.context["groups"]]
        self.assertEqual(labels, ["Graduate Students", "Undergraduate Researchers"])
        self.assertEqual(response.context["alumni"].count(), 2)
        self.assertContains(response, "Alex Kim")  # 교수님은 위쪽에 따로

    def test_research_filters(self):
        response = self.client.get("/research/?team=ai&status=ongoing")
        projects = list(response.context["projects"])
        self.assertTrue(projects)
        self.assertTrue(all(p.team == "ai" and p.is_ongoing for p in projects))
        finished = self.client.get("/research/?status=finished").context["projects"]
        self.assertTrue(all(not p.is_ongoing for p in finished))

    def test_publication_filters_and_search(self):
        response = self.client.get("/publications/?kind=journal")
        self.assertTrue(all(p.kind == "journal" for g in response.context["by_year"] for p in g["items"]))
        response = self.client.get("/publications/?year=2025")
        self.assertEqual([g["year"] for g in response.context["by_year"]], [2025])
        response = self.client.get("/publications/?q=nanopore")
        self.assertEqual(response.context["total"], 1)

    def test_unpublished_post_is_hidden(self):
        post = Post.objects.create(title="Draft", published=False)
        self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get("/news/"), "Draft")

    def test_news_kind_filter(self):
        response = self.client.get("/news/?kind=award")
        self.assertTrue(all(p.kind == "award" for p in response.context["page"].object_list))


class AuthorMatchingTests(TestCase):
    def test_members_are_matched_by_name_alias_and_korean_name(self):
        Person.objects.create(name="Guno Jung", author_aliases="Gunoh Jung")
        Person.objects.create(name="Jungbeom Ko", name_ko="고중범")
        pub = Publication(authors="Gunoh Jung*, Jane Doe, 고중범, J.-B. Smith", published=date(2026, 1, 1))
        matched = [a["person"].name if a["person"] else None for a in pub.author_list()]
        self.assertEqual(matched, ["Guno Jung", None, "Jungbeom Ko", None])

    def test_hyphen_and_case_insensitive(self):
        Person.objects.create(name="Ho-Seong Kang")
        pub = Publication(authors="hoseong kang, HO SEONG KANG", published=date(2026, 1, 1))
        self.assertEqual([a["person"] is not None for a in pub.author_list()], [False, True])


class ProjectStatusTests(TestCase):
    def test_ongoing_and_finished(self):
        today = date.today()
        a = Project.objects.create(title="Open", team="hw")
        b = Project.objects.create(title="Future end", team="hw", end_date=today + timedelta(days=30))
        c = Project.objects.create(title="Done", team="hw", end_date=today - timedelta(days=1))
        self.assertEqual(set(Project.objects.ongoing()), {a, b})
        self.assertEqual(set(Project.objects.finished()), {c})

    def test_slug_is_unique(self):
        a = Project.objects.create(title="Same title", team="hw")
        b = Project.objects.create(title="Same title", team="hw")
        self.assertNotEqual(a.slug, b.slug)
        self.assertEqual(self.client.get(b.get_absolute_url()).status_code, 200)

    def test_korean_title_slug(self):
        project = Project.objects.create(title="인공 망막 칩", team="hw")
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 200)


class LegacyRedirectTests(TestCase):
    def test_old_addresses_redirect_permanently(self):
        cases = {
            "/members/": "/people/",
            "/ai/members/": "/people/",
            "/projects/12/": "/research/",
            "/notices/3/": "/news/?kind=notice",
            "/hw/awards/": "/news/?kind=award",
            "/contact/": "/about/#contact",
            "/ai/": "/",
            "/hw/publications/": "/publications/",
        }
        for old, new in cases.items():
            with self.subTest(old=old):
                response = self.client.get(old)
                self.assertEqual(response.status_code, 301)
                self.assertEqual(response["Location"], new)


class UploadValidationTests(TestCase):
    def test_rejects_non_image_extension(self):
        bad = SimpleUploadedFile("evil.html", b"<script>", content_type="text/html")
        with self.assertRaises(ValidationError):
            for validator in image_validators:
                validator(bad)
