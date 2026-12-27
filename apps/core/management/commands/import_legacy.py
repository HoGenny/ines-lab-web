"""예전 iNES Lab 사이트(2023 ~ 2026)의 DB와 파일을 새 구조로 옮긴다.

    python manage.py import_legacy --db /path/to/old/db.sqlite3 --files /path/to/old/labweb
    python manage.py import_legacy ... --dry-run   # 옮길 내용만 세어 보고 저장하지 않는다
    python manage.py import_legacy ... --reset     # 지금 내용을 지우고 다시 옮긴다

--files 는 예전 프로젝트의 labweb 폴더다. 그 안의 upload/, static/ 에서 사진과 PDF를 찾는다.
예전 DB는 읽기만 하고 바꾸지 않는다.

과제와 공지는 예전 번호(id)를 그대로 써서 /projects/3/, /notices/2/ 같은 주소가 이어진다.
"""

import ast
import re
import sqlite3
from datetime import date, datetime, timezone as dt_timezone
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.core.models import LabInfo
from apps.news.models import Post, PostAttachment, PostImage
from apps.people.models import Person, ProfileEntry
from apps.publications.models import Publication
from apps.research.models import FundingAgency, Project, ProjectImage, ResearchArea

ROLE = {
    "CA": Person.Role.CO_ADVISOR, "PR": Person.Role.PROFESSOR, "RS": Person.Role.RESEARCHER,
    "PD": Person.Role.POSTDOC, "PHD": Person.Role.PHD, "MS": Person.Role.MS,
    "BSMS": Person.Role.BS_MS, "BS": Person.Role.UNDERGRAD,
}
KIND = {"JOUR": Publication.Kind.JOURNAL, "CONF": Publication.Kind.CONFERENCE, "SURV": Publication.Kind.SURVEY}
DOI_URL = re.compile(r"^https?://(?:dx\.)?doi\.org/(.+)$", re.IGNORECASE)
HANGUL = re.compile(r"[가-힣]")

# 연구실 연락처. 예전 템플릿에 적혀 있던 주소·전화번호는 틀려서 바로잡은 값이다. 비어 있을 때만 채운다.
LEGACY_CONTACT = {
    "name": "iNES 연구실",
    "address": "경기도 성남시 수정구 성남대로 1342,\n가천대학교 AI공학관 203호",
    "phone": "031-750-2612",
    "fax": "(+82) 032-820-4449",
    "email": "jungsuk@gachon.ac.kr",
    "map_embed_url": (
        "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d7532.825919828153!2d127.12815716303282"
        "!3d37.45686949773996!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x357ca9223b7f1c5f"
        "%3A0x91acd5ebf975573b!2z6rCA7LKc64yA7ZWZ6rWQIEFpIOqzte2Vmeq0gA!5e0!3m2!1sko!2skr"
        "!4v1681380392546!5m2!1sko!2skr"
    ),
}


def team(value):
    return {"HW": "hw", "AI": "ai"}.get((value or "").upper(), "")


def moment(value):
    """예전 DB의 시각. Django는 SQLite에 UTC 기준, 시간대 표시 없이 저장한다."""
    if not value:
        return None
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt_timezone.utc)


def day(value):
    """예전 시각을 한국 시간 기준 날짜로. 시각이 없는 값('2026-08-21')은 그대로."""
    if not value:
        return None
    if len(value) <= 10:
        return date.fromisoformat(value)
    return timezone.localdate(moment(value))


def split_name(raw):
    """'이수환 (Suhwan Lee)' → ('Suhwan Lee', '이수환')"""
    raw = (raw or "").strip()
    match = re.match(r"^(.*?)\s*\((.*?)\)\s*$", raw)
    if match:
        a, b = match.group(1).strip(), match.group(2).strip()
        return (a, b) if HANGUL.search(b) else (b, a)
    return raw, ""


def history_lines(*blocks):
    """'2020 · 가천대학교 학사' 형식의 줄을 (기간, 내용)으로."""
    for block in blocks:
        for line in (block or "").splitlines():
            if line.strip():
                period, sep, detail = line.partition(" · ")
                yield (period.strip(), detail.strip()) if sep else ("", line.strip())


class Command(BaseCommand):
    help = "예전 사이트 DB와 파일을 새 구조로 옮깁니다."

    def add_arguments(self, parser):
        parser.add_argument("--db", required=True, help="예전 db.sqlite3 경로")
        parser.add_argument("--files", required=True, help="예전 labweb 폴더 (upload/, static/ 이 있는 곳)")
        parser.add_argument("--reset", action="store_true", help="지금 내용을 지우고 다시 옮깁니다.")
        parser.add_argument("--dry-run", action="store_true", help="저장하지 않고 결과만 보여 줍니다.")

    def handle(self, *args, db, files, reset, dry_run, **options):
        db_path, self.root = Path(db), Path(files)
        if not db_path.is_file():
            raise CommandError(f"DB 파일이 없습니다: {db_path}")
        if not self.root.is_dir():
            raise CommandError(f"파일 폴더가 없습니다: {self.root}")
        has_content = any(m.objects.exists() for m in (Person, Project, Publication, Post, FundingAgency))
        if has_content and not reset:
            raise CommandError("이미 내용이 있습니다. 지우고 다시 옮기려면 --reset 을 붙이세요.")

        # 예전 DB는 읽기 전용으로 연다.
        self.src = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        self.src.row_factory = sqlite3.Row
        self.dry_run = dry_run
        self.reset = reset
        self.warnings = []
        self.copied = 0

        try:
            with transaction.atomic():
                if reset:
                    for model in (Post, Publication, Project, FundingAgency, ResearchArea, Person):
                        model.objects.all().delete()
                self.import_all()
                self.report()
                if dry_run:
                    transaction.set_rollback(True)
                    self.stdout.write(self.style.WARNING("--dry-run: 저장하지 않았습니다."))
        finally:
            self.src.close()

    # ── 도우미 ───────────────────────────────────────────────

    def rows(self, sql, *params):
        return self.src.execute(sql, params).fetchall()

    def find_file(self, value):
        """DB에 적힌 경로로 예전 파일을 찾는다. 'static/...' 은 저장소 정적 파일, 나머지는 업로드 파일."""
        if not value:
            return None
        for candidate in (self.root / value, self.root / "upload" / value, self.root / "media" / value):
            if candidate.is_file():
                return candidate
        self.warnings.append(f"파일 없음: {value}")
        return None

    def attach(self, field_file, value):
        """예전 파일을 새 저장소로 복사한다. 모델 저장은 부른 쪽에서 한다."""
        path = self.find_file(value)
        if path is None:
            return False
        if not self.dry_run:
            with path.open("rb") as fh:
                field_file.save(path.name, File(fh), save=False)
        self.copied += 1
        return True

    # ── 옮기기 ───────────────────────────────────────────────

    def import_all(self):
        self.import_lab_info(overwrite=self.reset)
        self.areas = self.import_areas()
        self.people = self.import_people()
        self.import_author_aliases()
        self.import_projects()
        self.import_publications()
        self.import_notices()
        self.import_awards()
        self.import_gallery()

    def import_lab_info(self, overwrite=False):
        lab = LabInfo.load()
        for field, value in LEGACY_CONTACT.items():
            if overwrite or not getattr(lab, field):
                setattr(lab, field, value)
        fax = self.rows("select fax from advisor_advisor where fax != '' limit 1")
        if fax and not lab.fax:
            lab.fax = fax[0]["fax"]
        lab.save()

    def import_areas(self):
        areas = {}
        for i, row in enumerate(self.rows("select * from area_area order by id")):
            area = ResearchArea(title=row["area_name"], team=team(row["team"]) or "hw",
                                summary=(row["area_description"] or "")[:255],
                                description=row["area_description"] or "", order=i)
            self.attach(area.image, row["photo"])
            area.save()
            areas[row["id"]] = area
        return areas

    def import_people(self):
        people = {}

        # 지도교수는 따로 있던 표(advisor_advisor)에서 옮긴다.
        professors = []
        for row in self.rows("select * from advisor_advisor order by id"):
            name, name_ko = split_name(row["name"])
            person = Person(
                name=name, name_ko=name_ko, role=Person.Role.PROFESSOR, team=team(row["team"]),
                title=row["position"] or "", department=row["affiliation"] or "",
                specialty=row["specialty"] or "", research_fields=row["research_fields"] or "",
                office=row["lab_location"] or "", phone=row["phone"] or "", email=row["email"] or "",
                bio=row["introduction"] or "", interests=row["keywords"] or "", order=0,
            )
            self.attach(person.photo, row["photo"])
            person.save()
            edu = self.rows("select * from advisor_educationexperience where advisor_id = ? order by id", row["id"])
            ProfileEntry.objects.bulk_create(
                ProfileEntry(person=person, kind=ProfileEntry.Kind.CAREER, period=e["date_range"] or "",
                             description=" / ".join(filter(None, [e["institution"], e["position"]])), order=i)
                for i, e in enumerate(edu)
            )
            professors.append(person)

        for row in self.rows("select * from member_member_list order by id"):
            role = ROLE.get(row["degree"], Person.Role.UNDERGRAD)
            # 구성원 표에도 교수님이 한 번 더 있었다. 같은 사람으로 이어 준다.
            if role == Person.Role.PROFESSOR and professors:
                people[row["id"]] = professors[0]
                continue
            name, name_ko = split_name(row["name"])
            email = row["email"] or ""
            person = Person(
                name=name, name_ko=name_ko, role=role,
                status=Person.Status.ALUMNI if row["status"] == "AL" else Person.Status.CURRENT,
                team=team(row["team"]), email="" if email.startswith("@") else email,
                department=row["department"] or "", motto=row["motto"] or "",
                # 예전 화면의 공동 지도교수 표기 ('AI 지도교수 · Co-Advisor')
                title=f"{row['team']} 지도교수 · Co-Advisor" if role == Person.Role.CO_ADVISOR else "",
                # 예전 정렬(과정 → 팀(AI 먼저) → 등록 순)을 그대로 유지
                order=(0 if row["team"] == "AI" else 1000) + row["id"],
            )
            self.attach(person.photo, row["main_photo"])
            person.save()
            # 예전 화면처럼 경력을 먼저, 학력은 최근 것부터
            entries = [(ProfileEntry.Kind.CAREER, p, d) for p, d in history_lines(row["career_history"])]
            entries += [(ProfileEntry.Kind.EDUCATION, p, d)
                        for p, d in reversed(list(history_lines(row["education_history"])))]
            ProfileEntry.objects.bulk_create(
                ProfileEntry(person=person, kind=k, period=p, description=d[:300], order=i)
                for i, (k, p, d) in enumerate(entries)
            )
            people[row["id"]] = person
        return people

    def import_author_aliases(self):
        """예전 코드(publications/author_matching.py)에 적혀 있던 저자 별칭을 구성원 정보로 옮긴다."""
        source = self.root / "publications" / "author_matching.py"
        if not source.is_file():
            return
        tree = ast.parse(source.read_text(encoding="utf-8"))
        aliases = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "AUTHOR_ALIASES" for t in node.targets):
                aliases = ast.literal_eval(node.value)
        persons = {p.name.casefold(): p for p in set(self.people.values()) | set(Person.objects.all())}
        for key, values in aliases.items():
            person = persons.get(key.casefold())
            if person is None:
                self.warnings.append(f"저자 별칭의 구성원을 찾지 못함: {key}")
                continue
            existing = [a for a in person.author_aliases.splitlines() if a.strip()]
            person.author_aliases = "\n".join(dict.fromkeys(existing + list(values)))
            person.save(update_fields=["author_aliases"])

    def import_projects(self):
        agencies = {}
        for row in self.rows("select * from project_fundingagency order by id"):
            agency = FundingAgency(short_name=row["name"], name=row["full_name"], tone=row["tone"] or "pending")
            self.attach(agency.logo, row["logo"])
            agency.save()
            agencies[row["id"]] = agency

        today = date.today()
        for row in self.rows("select * from project_projects order by id"):
            start, end = day(row["start_date"]), day(row["end_date"])
            # 새 사이트는 종료일로 진행 여부를 정한다. 예전 체크박스와 어긋나면 알려 준다.
            if row["is_ongoing"] and end and end < today:
                self.warnings.append(f"과제 {row['id']}: '진행 중'인데 종료일({end})이 지났습니다. 종료로 표시됩니다.")
            if not row["is_ongoing"] and end is None:
                self.warnings.append(f"과제 {row['id']}: '종료'인데 종료일이 없습니다. 진행 중으로 표시됩니다.")
            project = Project(
                pk=row["id"], title=row["name"], team=team(row["team"]) or "hw",
                summary=row["summary"] or "", description=row["description"] or "",
                start_date=start, end_date=end, keywords=row["keywords"] or "",
                github_url=row["github_link"] or "", paper_url=row["paper_link"] or "",
                other_url=row["other_link"] or "", category=row["project_category"] or "",
                code=row["project_codes"] or "", program=row["funding_label"] or "",
                agency=agencies.get(row["funding_agency_id"]), lead=self.people.get(row["project_lead_id"]),
            )
            project.save()
            members = self.rows("select member_list_id from project_projects_members where projects_id = ?", row["id"])
            project.members.set(self.people[m[0]] for m in members if m[0] in self.people)
            areas = self.rows("select area_id from project_projects_areas where projects_id = ?", row["id"])
            project.areas.set(self.areas[a[0]] for a in areas if a[0] in self.areas)
            photos = self.rows("select * from project_projectphoto where project_id = ? order by id", row["id"])
            for i, photo in enumerate(photos):
                image = ProjectImage(project=project, order=i)
                if self.attach(image.image, photo["photo"]):
                    image.save()

    def import_publications(self):
        project_ids = set(Project.objects.values_list("pk", flat=True))
        for row in self.rows("select * from publications_publication order by id"):
            link = (row["doi_link"] or "").strip()
            match = DOI_URL.match(link)
            doi, url = (match.group(1), "") if match else ("", link)
            pdf_link = (row["pdf_link"] or "").strip()
            # 예전 저장소에 함께 있던 PDF('/static/files/...')는 파일로 옮긴다.
            pdf_file = pdf_link.lstrip("/") if pdf_link.startswith("/static/") else row["pdf"]
            if pdf_link and not pdf_link.startswith("/static/"):
                if url:
                    self.warnings.append(f"논문 {row['id']}: 링크와 PDF 링크가 둘 다 있어 PDF 링크는 뺐습니다.")
                else:
                    url = pdf_link
            pub = Publication(
                kind=KIND.get(row["pub_type"], Publication.Kind.OTHER), team=team(row["team"]),
                title=row["title"], authors=row["authors"] or "", venue=row["publisher"] or "",
                details=(row["citation_text"] or "")[:200], published=day(row["published_date"]),
                doi=doi, url=url,
                project_id=row["related_project_id"] if row["related_project_id"] in project_ids else None,
            )
            self.attach(pub.pdf, pdf_file)
            pub.save()
            areas = self.rows("select area_id from publications_publication_areas where publication_id = ?", row["id"])
            pub.areas.set(self.areas[a[0]] for a in areas if a[0] in self.areas)

    def import_notices(self):
        for row in self.rows("select * from notice_notice order by id"):
            post = Post(
                pk=row["id"], kind=Post.Kind.NOTICE, team=team(row["team"]), title=row["title"],
                date=day(row["created_at"]), body=row["content"] or "", author=self.people.get(row["author_id"]),
            )
            self.attach(post.cover, row["cover_image"])
            post.save()
            # 작성·수정 시각은 auto 필드라 저장 뒤에 예전 값으로 맞춘다.
            Post.objects.filter(pk=post.pk).update(created_at=moment(row["created_at"]), updated_at=moment(row["updated_at"]))
            for img in self.rows('select * from notice_noticeimage where notice_id = ? order by "order", id', row["id"]):
                image = PostImage(post=post, caption=img["caption"] or img["alt_text"] or "", order=img["order"])
                if self.attach(image.image, img["image"]):
                    image.save()
            for att in self.rows('select * from notice_noticeattachment where notice_id = ? order by "order", id', row["id"]):
                attachment = PostAttachment(post=post, label=att["label"] or "", order=att["order"])
                if self.attach(attachment.file, att["file"]):
                    attachment.save()

    def import_awards(self):
        for row in self.rows("select * from awards_awards order by award_dates, id"):
            post = Post(kind=Post.Kind.AWARD, team=team(row["team"]), title=row["title"],
                        date=day(row["award_dates"]), body=row["contents"] or "", link=row["award_link"] or "")
            self.attach(post.cover, row["photo"])
            post.save()
            members = self.rows("select member_list_id from awards_awards_member where awards_id = ?", row["id"])
            post.people.set(self.people[m[0]] for m in members if m[0] in self.people)

    def import_gallery(self):
        for row in self.rows("select * from gallery_gallery order by upload_date, id"):
            post = Post(kind=Post.Kind.EVENT, team=team(row["team"]), title=row["title"],
                        date=day(row["upload_date"]), body=row["contents"] or "")
            self.attach(post.cover, row["photo_path"])
            post.save()

    def report(self):
        counts = {
            "구성원": Person.objects.count(),
            "이력": ProfileEntry.objects.count(),
            "연구 분야": ResearchArea.objects.count(),
            "지원 기관": FundingAgency.objects.count(),
            "과제": Project.objects.count(),
            "논문": Publication.objects.count(),
            "공지": Post.objects.filter(kind=Post.Kind.NOTICE).count(),
            "수상": Post.objects.filter(kind=Post.Kind.AWARD).count(),
            "활동 사진": Post.objects.filter(kind=Post.Kind.EVENT).count(),
            "복사한 파일": self.copied,
        }
        for label, count in counts.items():
            self.stdout.write(f"  {label}: {count}")
        for warning in self.warnings:
            self.stdout.write(self.style.WARNING(f"  ! {warning}"))
        self.stdout.write(self.style.SUCCESS("옮기기를 마쳤습니다."))
