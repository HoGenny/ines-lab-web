from datetime import date, timedelta
from importlib import import_module

from django.apps import apps
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase

from apps.core.models import LabInfo
from apps.core.validators import image_validators
from apps.news.models import Post
from apps.people.models import Person
from apps.publications.models import Publication
from apps.research.models import Project

PAGES = ["/", "/about/", "/contact/", "/members/", "/members/?section=students", "/members/?section=alumni",
         "/publications/", "/publications/?section=presentation", "/projects/", "/notices/", "/awards/", "/gallery/"]


class EmptySiteTests(TestCase):
    """내용이 하나도 없어도 모든 페이지가 열려야 한다."""

    def test_pages_open_without_content(self):
        for url in PAGES:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_health_robots_sitemap(self):
        self.assertEqual(self.client.get("/health/").content, b"ok")
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /admin/")
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)

    def test_bad_query_values_fall_back(self):
        response = self.client.get("/members/?section=evil&team=zzz")
        self.assertEqual(response.context["members_section"], "professor")
        self.assertEqual(response.context["selected_team"], "all")


class SeededSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_pages_render_with_content(self):
        notice = Post.objects.filter(kind=Post.Kind.NOTICE).first()
        for url in PAGES + [Project.objects.first().get_absolute_url(), notice.get_absolute_url()]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_members_sections(self):
        professor = self.client.get("/members/")
        self.assertEqual([p.name for p in professor.context["advisors"]], ["Alex Kim"])
        self.assertEqual([p.name for p in professor.context["co_advisors"]], ["Chris Park"])
        students = self.client.get("/members/?section=students").context["current_members"]
        self.assertTrue(students)
        self.assertTrue(all(p.status == "current" and p.role not in ("professor", "co_advisor") for p in students))
        alumni = self.client.get("/members/?section=alumni").context["alumni_members"]
        self.assertEqual({p.name for p in alumni}, {"Sujin Yoon", "Kevin Oh"})

    def test_members_team_filter(self):
        students = self.client.get("/members/?section=students&team=ai").context["current_members"]
        self.assertTrue(students)
        self.assertTrue(all(p.team in ("ai", "") for p in students))

    def test_recent_publications_attached_to_members(self):
        students = self.client.get("/members/?section=students").context["current_members"]
        jiwoo = next(p for p in students if p.name == "Jiwoo Han")
        self.assertTrue(jiwoo.recent_papers)
        self.assertTrue(all(not p.is_presentation for p in jiwoo.recent_papers))
        self.assertTrue(all(p.is_presentation for p in jiwoo.recent_presentations))

    def test_publication_sections(self):
        papers = self.client.get("/publications/").context["publications_by_year"]
        self.assertTrue(all(p.kind != "conference" for items in papers.values() for p in items))
        talks = self.client.get("/publications/?section=presentation").context["publications_by_year"]
        self.assertTrue(talks)
        self.assertTrue(all(p.kind == "conference" for items in talks.values() for p in items))

    def test_project_team_filter(self):
        page = self.client.get("/projects/?team=ai").context["projects"]
        self.assertTrue(all(p.team == "ai" for p in page))

    def test_unpublished_notice_is_hidden(self):
        post = Post.objects.create(title="Draft", published=False)
        self.assertEqual(self.client.get(f"/notices/{post.pk}/").status_code, 404)
        self.assertNotContains(self.client.get("/notices/"), "Draft")

    def test_award_is_not_a_notice(self):
        award = Post.objects.filter(kind=Post.Kind.AWARD).first()
        self.assertEqual(self.client.get(f"/notices/{award.pk}/").status_code, 404)
        self.assertContains(self.client.get("/awards/"), award.title)

    def test_notice_neighbors_follow_numbers(self):
        # 예전 사이트처럼 글 번호 순으로 이전·다음 글을 고른다.
        first, last = Post.objects.filter(kind=Post.Kind.NOTICE).order_by("pk")[:2]
        response = self.client.get(f"/notices/{last.pk}/")
        self.assertEqual(response.context["prev_notice"], first)
        self.assertIsNone(response.context["next_notice"])


class ConsistencyTests(TestCase):
    """페이지마다 다른 정보가 보이지 않는지 확인한다."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_contact_is_the_same_everywhere(self):
        lab = LabInfo.load()
        lab.phone = "031-000-1234"
        lab.save()
        for url in ("/", "/contact/", "/members/"):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), 'href="tel:031-000-1234"')

    def test_home_paper_count_matches_papers_page(self):
        home = self.client.get("/").context["counts"]["papers"]
        self.assertEqual(home, self.client.get("/publications/").context["publication_count"])
        self.assertLess(home, Publication.objects.count())

    def test_gallery_menu_appears_only_with_photos(self):
        self.assertContains(self.client.get("/notices/"), 'href="/gallery/"')
        Post.objects.filter(kind=Post.Kind.EVENT).update(published=False)
        self.assertNotContains(self.client.get("/notices/"), 'href="/gallery/"')
        self.assertEqual(self.client.get("/gallery/").status_code, 200)

    def test_publication_search_keeps_filters(self):
        response = self.client.get("/publications/?section=papers&team=hw&q=NANOPORE")
        self.assertEqual(response.context["publication_count"], 1)
        self.assertContains(response, "?section=papers&amp;team=ai&amp;q=NANOPORE")
        self.assertContains(response, "?section=presentation&amp;team=hw&amp;q=NANOPORE")

    def test_publication_search_without_result(self):
        response = self.client.get("/publications/", {"q": "<b>없는 논문"})
        self.assertContains(response, "검색 결과가 없습니다.")
        self.assertNotContains(response, "<b>없는 논문")

    def test_project_filter_is_only_on_the_list(self):
        self.assertContains(self.client.get("/projects/?team=hw"), "section-local-nav")
        detail = self.client.get(Project.objects.first().get_absolute_url())
        self.assertNotContains(detail, "section-local-nav")


class ContactCorrectionTests(TestCase):
    migration = import_module("apps.core.migrations.0002_correct_contact")

    def run_with_phone(self, phone):
        lab = LabInfo.load()
        lab.phone = phone
        lab.save()
        self.migration.correct_contact(apps, None)
        return LabInfo.load().phone

    def test_only_the_known_wrong_number_is_replaced(self):
        self.assertEqual(self.run_with_phone("(+82) 032-820-4253"), "031-750-2612")
        self.assertEqual(self.run_with_phone("031-111-2222"), "031-111-2222")


class AuthorMatchingTests(TestCase):
    def test_members_are_matched_by_name_alias_and_korean_name(self):
        Person.objects.create(name="Guno Jung", author_aliases="Gunoh Jung")
        Person.objects.create(name="Jungbeom Ko", name_ko="고중범")
        pub = Publication(authors="Gunoh Jung*, Jane Doe, 고중범, J.-B. Smith", published=date(2026, 1, 1))
        matched = [a["person"].name if a["person"] else None for a in pub.author_list()]
        self.assertEqual(matched, ["Guno Jung", None, "Jungbeom Ko", None])

    def test_spacing_hyphen_and_case_are_ignored(self):
        Person.objects.create(name="Ho-Seong Kang")
        pub = Publication(authors="hoseong kang, HO SEONG KANG and Jane Doe", published=date(2026, 1, 1))
        self.assertEqual([a["person"] is not None for a in pub.author_list()], [True, True, False])


class ProjectTests(TestCase):
    def test_ongoing_and_finished(self):
        today = date.today()
        a = Project.objects.create(title="Open", team="hw")
        b = Project.objects.create(title="Future end", team="hw", end_date=today + timedelta(days=30))
        c = Project.objects.create(title="Done", team="hw", end_date=today - timedelta(days=1))
        self.assertEqual(set(Project.objects.ongoing()), {a, b})
        self.assertEqual(set(Project.objects.finished()), {c})

    def test_branding_without_agency(self):
        project = Project.objects.create(title="No agency", team="ai")
        self.assertEqual(project.branding["tone"], "pending")
        self.assertEqual(project.branding["label"], "연구지원기관")


class LegacyRedirectTests(TestCase):
    def test_old_team_addresses_redirect_permanently(self):
        cases = {
            "/ai/members/": "/members/?section=students&team=ai",
            "/hw/members/alumni/": "/members/?section=alumni&team=hw",
            "/ai/advisors/": "/members/?section=professor&team=all",
            "/hw/projects/": "/projects/?team=hw",
            "/hw/projects/12/": "/projects/12/",
            "/ai/notices/3/": "/notices/3/",
            "/ai/publications/CONF/": "/publications/?section=presentation&team=ai",
            "/hw/publications/JOUR/": "/publications/?section=papers&team=hw",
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
