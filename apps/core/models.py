from django.db import models


class Team(models.TextChoices):
    HW = "hw", "HW"
    AI = "ai", "AI"


class LabInfo(models.Model):
    """연구실 연락처. 한 개만 둔다. 푸터와 Location 페이지에 쓰인다."""

    name = models.CharField("연구실 이름", max_length=100, default="iNES 연구실")
    address = models.CharField("주소", max_length=300, blank=True)
    phone = models.CharField("전화번호", max_length=40, blank=True)
    fax = models.CharField("팩스", max_length=40, blank=True)
    email = models.EmailField("대표 이메일", blank=True)
    map_embed_url = models.URLField("지도 embed 주소", max_length=1000, blank=True,
                                    help_text="Google 지도 → 공유 → 지도 퍼가기의 src 값")

    class Meta:
        verbose_name = "연구실 연락처"
        verbose_name_plural = "연구실 연락처"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
