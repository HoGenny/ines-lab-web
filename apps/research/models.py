from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import Team
from apps.core.validators import image_validators, logo_validators
from apps.people.models import Person


def unique_slug(instance, value, field="slug"):
    base = slugify(value, allow_unicode=True)[:80] or "item"
    model = type(instance)
    slug, n = base, 2
    while model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


class ResearchArea(models.Model):
    title = models.CharField("분야명", max_length=150)
    slug = models.SlugField("주소용 이름", max_length=100, unique=True, blank=True, allow_unicode=True)
    team = models.CharField("팀", max_length=2, choices=Team.choices)
    summary = models.CharField("한 줄 설명", max_length=255)
    description = models.TextField("설명", blank=True)
    image = models.ImageField("사진", upload_to="areas/", blank=True, validators=image_validators)
    order = models.PositiveSmallIntegerField("순서", default=0)

    class Meta:
        verbose_name = "연구 분야"
        verbose_name_plural = "연구 분야"
        ordering = ["team", "order", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("project_list") + f"#{self.slug}"


class FundingAgency(models.Model):
    """과제 카드 윗부분에 표시되는 지원 기관."""

    class Tone(models.TextChoices):
        GACHON = "gachon", "가천대학교 (파랑)"
        NRF = "nrf", "한국연구재단 (하늘색)"
        KRIBB = "kribb", "한국생명공학연구원 (남색)"
        MSIT = "msit", "과학기술정보통신부 (짙은 남색)"
        PENDING = "pending", "기본 (회색)"

    short_name = models.CharField("약칭", max_length=50, help_text="로고가 없을 때 크게 표시. 예: NRF")
    name = models.CharField("기관명", max_length=150, help_text="예: 한국연구재단")
    logo = models.FileField("로고", upload_to="agencies/", blank=True, validators=logo_validators,
                            help_text="가로로 긴 로고. 비워 두면 약칭과 기관명이 글자로 표시됩니다.")
    tone = models.CharField("카드 색상", max_length=20, choices=Tone.choices, default=Tone.PENDING)

    class Meta:
        verbose_name = "지원 기관"
        verbose_name_plural = "지원 기관"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProjectQuerySet(models.QuerySet):
    def ongoing(self):
        today = timezone.localdate()
        return self.filter(models.Q(end_date__isnull=True) | models.Q(end_date__gte=today))

    def finished(self):
        return self.filter(end_date__lt=timezone.localdate())


class Project(models.Model):
    title = models.CharField("과제명", max_length=255)
    team = models.CharField("팀", max_length=2, choices=Team.choices)
    summary = models.CharField("한 줄 요약", max_length=255, blank=True)
    description = models.TextField("과제 개요", blank=True)
    cover = models.ImageField("대표 사진", upload_to="projects/", blank=True, validators=image_validators)
    start_date = models.DateField("시작일", null=True, blank=True)
    end_date = models.DateField("종료일", null=True, blank=True, help_text="비워 두면 진행 중으로 표시")
    agency = models.ForeignKey(
        FundingAgency, on_delete=models.SET_NULL, null=True, blank=True, related_name="projects",
        verbose_name="지원 기관",
    )
    program = models.CharField("지원 사업 구분", max_length=150, blank=True,
                               help_text="카드에 표시. 비워 두면 '연구지원기관'. 예: 중견연구")
    category = models.CharField("과제 유형", max_length=150, blank=True)
    code = models.CharField("과제 번호", max_length=100, blank=True)
    lead = models.ForeignKey(
        Person, on_delete=models.SET_NULL, null=True, blank=True, related_name="led_projects",
        verbose_name="책임자",
    )
    members = models.ManyToManyField(Person, blank=True, related_name="projects", verbose_name="참여 구성원")
    areas = models.ManyToManyField(ResearchArea, blank=True, related_name="projects", verbose_name="연구 분야")
    keywords = models.CharField("키워드", max_length=255, blank=True, help_text="쉼표로 구분")
    github_url = models.URLField("GitHub", blank=True)
    paper_url = models.URLField("논문", blank=True)
    other_url = models.URLField("기타 링크", blank=True)
    featured = models.BooleanField("첫 화면에 표시", default=False)

    objects = ProjectQuerySet.as_manager()

    class Meta:
        verbose_name = "연구 과제"
        verbose_name_plural = "연구 과제"
        ordering = ["-start_date", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.pk])

    @property
    def branding(self):
        """카드 윗부분 지원 기관 영역에 표시할 값."""
        label = self.program or "연구지원기관"
        agency = self.agency
        if agency is None:
            return {"name": "RESEARCH", "descriptor": "지원기관 확인 필요", "label": label,
                    "tone": "pending", "logo_url": ""}
        return {"name": agency.short_name, "descriptor": agency.name, "label": label,
                "tone": agency.tone, "logo_url": agency.logo.url if agency.logo else ""}

    @property
    def is_ongoing(self):
        return self.end_date is None or self.end_date >= timezone.localdate()

    @property
    def keyword_list(self):
        return [k.strip() for k in self.keywords.split(",") if k.strip()]

    @property
    def period(self):
        start = self.start_date.strftime("%Y.%m") if self.start_date else ""
        end = self.end_date.strftime("%Y.%m") if self.end_date else "present"
        return f"{start} – {end}" if start else ""


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("사진", upload_to="projects/", validators=image_validators)
    caption = models.CharField("설명", max_length=255, blank=True)
    order = models.PositiveSmallIntegerField("순서", default=0)

    class Meta:
        verbose_name = "과제 사진"
        verbose_name_plural = "과제 사진"
        ordering = ["order", "pk"]
