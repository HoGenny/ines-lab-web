from django.db import models
from django.urls import reverse
from django.utils import timezone

from apps.core.models import Team
from apps.core.validators import document_validators, image_validators
from apps.people.models import Person


class Post(models.Model):
    """공지·수상·행사 소식을 한 모델로 관리한다."""

    class Kind(models.TextChoices):
        NOTICE = "notice", "공지"
        AWARD = "award", "수상"
        EVENT = "event", "활동 사진"

    kind = models.CharField("구분", max_length=10, choices=Kind.choices, default=Kind.NOTICE)
    team = models.CharField("팀", max_length=2, choices=Team.choices, blank=True)
    title = models.CharField("제목", max_length=255)
    date = models.DateField("날짜", default=timezone.localdate)
    summary = models.CharField("요약", max_length=300, blank=True, help_text="목록에 보일 한두 문장")
    body = models.TextField("내용", blank=True)
    cover = models.ImageField("대표 사진", upload_to="news/", blank=True, validators=image_validators)
    author = models.ForeignKey(
        Person, on_delete=models.SET_NULL, null=True, blank=True, related_name="authored_posts",
        verbose_name="작성자",
    )
    people = models.ManyToManyField(
        Person, blank=True, related_name="posts", verbose_name="관련 구성원", help_text="수상자, 발표자 등"
    )
    link = models.URLField("관련 링크", blank=True)
    pinned = models.BooleanField("맨 위에 고정", default=False)
    published = models.BooleanField("공개", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "소식"
        verbose_name_plural = "소식"
        ordering = ["-pinned", "-date", "-pk"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        if self.kind == self.Kind.AWARD:
            return reverse("award_list")
        if self.kind == self.Kind.EVENT:
            return reverse("gallery")
        return reverse("notice_detail", args=[self.pk])

    @property
    def team_label(self):
        return {"hw": "Hardware Team", "ai": "AI Team"}.get(self.team, "iNES Lab")

    @property
    def thumbnail(self):
        if self.cover:
            return self.cover
        first = self.images.first()
        return first.image if first else None


class PostImage(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("사진", upload_to="news/", validators=image_validators)
    caption = models.CharField("설명", max_length=255, blank=True)
    order = models.PositiveSmallIntegerField("순서", default=0)

    class Meta:
        verbose_name = "사진"
        verbose_name_plural = "사진"
        ordering = ["order", "pk"]


class PostAttachment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField("파일", upload_to="attachments/", validators=document_validators)
    label = models.CharField("표시 이름", max_length=200, blank=True)
    order = models.PositiveSmallIntegerField("순서", default=0)

    class Meta:
        verbose_name = "첨부파일"
        verbose_name_plural = "첨부파일"
        ordering = ["order", "pk"]

    @property
    def display_name(self):
        return self.label or self.file.name.rsplit("/", 1)[-1]

    @property
    def file_type(self):
        return self.file.name.rsplit(".", 1)[-1].upper() if "." in self.file.name else "FILE"
