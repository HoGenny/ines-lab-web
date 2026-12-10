"""예전 사이트 DB 가져오기(import_legacy) 테스트. 예전 DB 구조를 작게 흉내 내 쓴다."""

import io
import shutil
import sqlite3
import tempfile
from pathlib import Path

from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings

from apps.core.models import LabInfo
from apps.news.models import Post
from apps.people.models import Person
from apps.publications.models import Publication
from apps.research.models import FundingAgency, Project

SCHEMA = """
create table advisor_advisor (id integer primary key, team text, name text, affiliation text, position text,
  research_fields text, lab_location text, specialty text, phone text, email text, fax text, introduction text,
  keywords text, photo text);
create table advisor_educationexperience (id integer primary key, date_range text, institution text, position text,
  advisor_id integer);
create table area_area (id integer primary key, area_name text, area_description text, team text, photo text);
create table member_member_list (id integer primary key, degree text, email text, department text, status text,
  motto text, name text, main_photo text, hobby_photo text, team text, education_history text, career_history text);
create table project_fundingagency (id integer primary key, name text, full_name text, logo text, tone text);
create table project_projects (id integer primary key, team text, name text, description text, start_date text,
  end_date text, keywords text, github_link text, paper_link text, other_link text, project_lead_id integer,
  is_ongoing integer, project_category text, project_codes text, summary text, funding_label text,
  funding_agency_id integer);
create table project_projects_members (id integer primary key, projects_id integer, member_list_id integer);
create table project_projects_areas (id integer primary key, projects_id integer, area_id integer);
create table project_projectphoto (id integer primary key, photo text, project_id integer);
create table publications_publication (id integer primary key, team text, pub_type text, title text, authors text,
  citation_text text, published_date text, doi_link text, pdf text, pdf_link text, publisher text,
  related_project_id integer);
create table publications_publication_areas (id integer primary key, publication_id integer, area_id integer);
create table notice_notice (id integer primary key, title text, created_at text, updated_at text, content text,
  author_id integer, team text, cover_image text);
create table notice_noticeimage (id integer primary key, alt_text text, caption text, "order" integer,
  notice_id integer, image text);
create table notice_noticeattachment (id integer primary key, label text, "order" integer, notice_id integer, file text);
create table awards_awards (id integer primary key, award_dates text, award_link text, contents text, title text,
  team text, photo text);
create table awards_awards_member (id integer primary key, awards_id integer, member_list_id integer);
create table gallery_gallery (id integer primary key, photo_path text, contents text, title text, upload_date text,
  team text);
"""

DATA = """
insert into advisor_advisor values (1, 'HW', '홍길동 (Gildong Hong)', 'AI융합대학', '교수', '', '', '', '', 'prof@example.com',
  '(+82) 000', '', '회로', '');
insert into advisor_educationexperience values (1, '2014 – 현재', '예시대학교', '교수', 1);
insert into member_member_list values (1, 'PR', 'prof@example.com', '', 'CU', '', '홍길동 (Gildong Hong)', '', '', 'HW', '', '');
insert into member_member_list values (2, 'MS', '@gachon.ac.kr', 'Dept', 'CU', '', '김예시 (Yesi Kim)', 'upload/kim.png', '',
  'AI', '2024 · 예시대학교 학사', '2025 · 인턴');
insert into member_member_list values (3, 'BS', 'lee@example.com', '', 'AL', '', 'Jane Lee', '', '', 'OT', '', '');
insert into project_fundingagency values (1, 'NRF', '한국연구재단', 'static/images/logo/nrf.png', 'nrf');
insert into project_projects values (7, 'HW', '예시 과제', '', '2025-01-01 00:00:00', '2026-12-31 00:00:00', 'a, b',
  '', '', '', 1, 1, '', '', '요약', '기초연구', 1);
insert into project_projects_members values (1, 7, 2);
insert into publications_publication values (1, 'AI', 'JOUR', 'Paper A', 'Yesi Kim, Jane Doe', '', '2025-04-01',
  'https://doi.org/10.1000/abc', '', '', 'Journal', 7);
insert into publications_publication values (2, 'HW', 'CONF', 'Talk B', 'Gildong Hong', '', '2026-06-01',
  '', '', '/static/files/b.pdf', '학회', null);
insert into notice_notice values (5, '공지', '2026-06-26 15:30:00', '2026-06-27 00:00:00', '본문', 2, 'LAB', '');
insert into awards_awards values (1, '2022-11-01 00:00:00', '', '내용', '수상', 'AI', '');
insert into awards_awards_member values (1, 1, 2);
"""


class ImportLegacyTests(TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.media = self.tmp / "media"
        db = sqlite3.connect(self.tmp / "old.sqlite3")
        db.executescript(SCHEMA + DATA)
        db.commit()
        db.close()
        for name in ("upload/kim.png", "static/images/logo/nrf.png", "static/files/b.pdf"):
            (self.tmp / name).parent.mkdir(parents=True, exist_ok=True)
            (self.tmp / name).write_bytes(b"x")

    def run_import(self, *extra):
        out = io.StringIO()
        with override_settings(MEDIA_ROOT=self.media):
            call_command("import_legacy", "--db", str(self.tmp / "old.sqlite3"), "--files", str(self.tmp),
                         *extra, stdout=out)
        return out.getvalue()

    def test_imports_people_projects_publications_and_posts(self):
        self.run_import()

        prof = Person.objects.get(role=Person.Role.PROFESSOR)
        self.assertEqual((prof.name, prof.name_ko), ("Gildong Hong", "홍길동"))
        self.assertEqual(Person.objects.filter(role=Person.Role.PROFESSOR).count(), 1)  # 두 표의 교수님이 한 사람으로
        self.assertEqual(prof.entries.get().description, "예시대학교 / 교수")

        kim = Person.objects.get(name="Yesi Kim")
        self.assertEqual((kim.role, kim.team, kim.email), (Person.Role.MS, "ai", ""))  # 빈 기본 이메일은 버린다
        self.assertTrue(kim.photo.name.startswith("people/"))
        self.assertEqual([e.kind for e in kim.entries.all()], ["career", "education"])
        lee = Person.objects.get(name="Jane Lee")
        self.assertEqual((lee.status, lee.team), (Person.Status.ALUMNI, ""))

        project = Project.objects.get()
        self.assertEqual(project.pk, 7)  # /projects/7/ 주소 유지
        self.assertEqual((project.lead, project.program, project.agency.short_name), (prof, "기초연구", "NRF"))
        self.assertEqual(list(project.members.all()), [kim])

        paper = Publication.objects.get(title="Paper A")
        self.assertEqual((paper.kind, paper.doi, paper.url, paper.project), ("journal", "10.1000/abc", "", project))
        self.assertEqual(paper.author_list()[0]["person"], kim)
        talk = Publication.objects.get(title="Talk B")
        self.assertTrue(talk.pdf.name.endswith(".pdf"))  # 저장소에 있던 PDF는 파일로 옮긴다
        self.assertTrue(talk.is_presentation)

        notice = Post.objects.get(kind=Post.Kind.NOTICE)
        self.assertEqual((notice.pk, notice.team, notice.author), (5, "", kim))  # /notices/5/ 주소 유지
        self.assertEqual(str(notice.date), "2026-06-27")  # UTC로 저장된 시각을 한국 날짜로
        award = Post.objects.get(kind=Post.Kind.AWARD)
        self.assertEqual(list(award.people.all()), [kim])
        self.assertEqual(LabInfo.load().fax, "(+82) 032-820-4449")

    def test_refuses_to_overwrite_without_reset_and_dry_run_saves_nothing(self):
        self.run_import()
        with self.assertRaises(CommandError):
            self.run_import()
        self.run_import("--reset")
        self.assertEqual(Person.objects.count(), 3)

        self.run_import("--reset", "--dry-run")
        self.assertEqual(Person.objects.count(), 3)  # 지우기도 되돌린다
        for model in (Post, Publication, Project, Person):
            model.objects.all().delete()
        FundingAgency.objects.all().delete()
        self.run_import("--dry-run")
        self.assertFalse(Person.objects.exists())
