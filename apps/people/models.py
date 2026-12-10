import re
import unicodedata

from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from apps.core.models import Team
from apps.core.validators import image_validators


def normalize_name(name):
    """저자 이름 비교용: 영문 소문자·숫자·한글만 남긴다. (Ho-Seong Kang == hoseong kang)"""
    text = unicodedata.normalize("NFKC", name).casefold()
    return re.sub(r"[^0-9a-z가-힣]+", "", text)


class Person(models.Model):
    class Role(models.TextChoices):
        PROFESSOR = "professor", "교수"
        CO_ADVISOR = "co_advisor", "공동 지도교수"
        POSTDOC = "postdoc", "박사후연구원"
        RESEARCHER = "researcher", "연구원"
        PHD = "phd", "박사과정"
        MS = "ms", "석사과정"
        BS_MS = "bs_ms", "학석사 과정"
        UNDERGRAD = "undergrad", "학사과정"

    class Status(models.TextChoices):
        CURRENT = "current", "재학·재직"
        ALUMNI = "alumni", "졸업·수료"

    # 목록에서 보여 줄 순서
    ROLE_ORDER = [r.value for r in Role]

    name = models.CharField("이름(영문)", max_length=100, help_text="예: Hojin Shin")
    name_ko = models.CharField("이름(한글)", max_length=50, blank=True)
    slug = models.SlugField("주소용 이름", max_length=120, unique=True, blank=True)
    role = models.CharField("과정·직위", max_length=20, choices=Role.choices, default=Role.MS)
    status = models.CharField("상태", max_length=10, choices=Status.choices, default=Status.CURRENT)
    team = models.CharField("팀", max_length=2, choices=Team.choices, blank=True)
    photo = models.ImageField("사진", upload_to="people/", blank=True, validators=image_validators)
    email = models.EmailField("이메일", blank=True)
    show_email = models.BooleanField("이메일 공개", default=True)
    department = models.CharField("학과", max_length=150, blank=True)
    title = models.CharField("직위", max_length=150, blank=True, help_text="교수님 직위. 예: 부교수")
    specialty = models.CharField("전공분야", max_length=200, blank=True)
    phone = models.CharField("사무실 전화", max_length=40, blank=True)
    office = models.CharField("사무실 주소", max_length=200, blank=True)
    interests = models.CharField("키워드", max_length=255, blank=True, help_text="쉼표로 구분")
    research_fields = models.TextField("관심 연구/교육 분야", blank=True)
    bio = models.TextField("소개", blank=True)
    motto = models.CharField("한마디", max_length=100, blank=True)
    start_year = models.PositiveSmallIntegerField("합류 연도", null=True, blank=True)
    end_year = models.PositiveSmallIntegerField("졸업·퇴사 연도", null=True, blank=True)
    current_position = models.CharField("현재 소속 (졸업생)", max_length=200, blank=True)
    website = models.URLField("홈페이지", blank=True)
    github = models.URLField("GitHub", blank=True)
    scholar = models.URLField("Google Scholar", blank=True)
    author_aliases = models.TextField(
        "논문 저자 표기",
        blank=True,
        help_text="논문에 다른 이름으로 실린 경우 한 줄에 하나씩. 예: Gunoh Jung",
    )
    order = models.PositiveSmallIntegerField("정렬 순서", default=100, help_text="작을수록 앞")

    class Meta:
        verbose_name = "구성원"
        verbose_name_plural = "구성원"
        ordering = ["order", "start_year", "name"]

    def __str__(self):
        return f"{self.name_ko} ({self.name})" if self.name_ko else self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "person"
            slug, n = base, 2
            while Person.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        if self.role in (self.Role.PROFESSOR, self.Role.CO_ADVISOR):
            return reverse("members") + "?section=professor"
        section = "alumni" if self.status == self.Status.ALUMNI else "students"
        return reverse("members") + f"?section={section}#{self.slug}"

    @property
    def display_name(self):
        return str(self)

    @property
    def team_label(self):
        return {"hw": "HW Team", "ai": "AI Team"}.get(self.team, "")

    @property
    def public_email(self):
        return self.email if self.show_email else ""

    @property
    def interest_list(self):
        return [s.strip() for s in self.interests.split(",") if s.strip()]

    @property
    def display_title(self):
        return self.title or self.get_role_display()

    def name_variants(self):
        names = {normalize_name(n) for n in [self.name, self.name_ko, *self.author_aliases.splitlines()]}
        names.discard("")
        return names


class ProfileEntry(models.Model):
    """학력·경력·수상 등 이력 한 줄."""

    class Kind(models.TextChoices):
        EDUCATION = "education", "학력"
        CAREER = "career", "경력"
        HONOR = "honor", "수상·활동"

    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name="entries")
    kind = models.CharField("구분", max_length=10, choices=Kind.choices)
    period = models.CharField("기간", max_length=50, blank=True, help_text="예: 2015 – 2018")
    description = models.CharField("내용", max_length=300)
    order = models.PositiveSmallIntegerField("순서", default=0)

    class Meta:
        verbose_name = "이력"
        verbose_name_plural = "이력"
        ordering = ["kind", "order", "-period"]

    def __str__(self):
        return f"{self.period} {self.description}".strip()

    # 교수님 이력처럼 '기관 / 직위' 두 줄로 적으면 첫 줄을 굵게 보여 준다.
    @property
    def headline(self):
        return self.description.split(" / ", 1)[0]

    @property
    def detail(self):
        return self.description.split(" / ", 1)[1] if " / " in self.description else ""
