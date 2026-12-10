from django.db import models

from .validators import image_validators


class Team(models.TextChoices):
    HW = "hw", "Hardware"
    AI = "ai", "AI"


class LabInfo(models.Model):
    """연구실 기본 정보. 한 개만 둔다."""

    name = models.CharField("연구실 이름", max_length=100, default="iNES Lab")
    full_name = models.CharField(
        "정식 명칭", max_length=200, default="Intelligent Nano-Bio Electronic Systems Laboratory"
    )
    tagline = models.CharField("한 줄 소개", max_length=200, blank=True)
    intro = models.TextField("소개", blank=True)
    hero_image = models.ImageField("첫 화면 사진", upload_to="lab/", blank=True, validators=image_validators)
    university = models.CharField("소속", max_length=200, default="Gachon University")
    address = models.CharField("주소", max_length=300, blank=True)
    room = models.CharField("연구실 위치", max_length=200, blank=True)
    email = models.EmailField("대표 이메일", blank=True)
    phone = models.CharField("전화번호", max_length=40, blank=True)
    map_url = models.URLField("지도 링크", blank=True)
    recruiting = models.TextField("학생 모집 안내", blank=True)

    class Meta:
        verbose_name = "연구실 정보"
        verbose_name_plural = "연구실 정보"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
