import re

from django.db import models

from apps.core.models import Team
from apps.core.validators import pdf_validators
from apps.people.models import Person, normalize_name
from apps.research.models import Project, ResearchArea


class PublicationQuerySet(models.QuerySet):
    def presentations(self):
        return self.filter(kind__in=Publication.PRESENTATION_KINDS)

    def papers(self):
        return self.exclude(kind__in=Publication.PRESENTATION_KINDS)

    def search(self, text):
        return self.filter(
            models.Q(title__icontains=text) | models.Q(authors__icontains=text) | models.Q(venue__icontains=text)
        )


class Publication(models.Model):
    class Kind(models.TextChoices):
        JOURNAL = "journal", "학술지"
        CONFERENCE = "conference", "학회 발표"
        SURVEY = "survey", "서베이"
        PATENT = "patent", "특허"
        OTHER = "other", "기타"

    # 목록의 Presentation 탭에 들어가는 종류. 나머지는 Papers 탭.
    PRESENTATION_KINDS = [Kind.CONFERENCE]

    kind = models.CharField("구분", max_length=12, choices=Kind.choices, default=Kind.JOURNAL)
    team = models.CharField("팀", max_length=2, choices=Team.choices, blank=True)
    title = models.CharField("제목", max_length=400)
    authors = models.TextField("저자", help_text="논문에 적힌 순서대로, 쉼표로 구분")
    venue = models.CharField("학술지·학회", max_length=300, blank=True)
    details = models.CharField("권·호·쪽", max_length=200, blank=True, help_text="예: vol. 12, no. 3, pp. 1–10")
    published = models.DateField("발표일")
    domestic = models.BooleanField("국내", default=False)
    doi = models.CharField("DOI", max_length=200, blank=True, help_text="예: 10.1109/XXXX.2026.123456")
    url = models.URLField("링크", blank=True)
    pdf = models.FileField("PDF", upload_to="papers/", blank=True, validators=pdf_validators)
    areas = models.ManyToManyField(ResearchArea, blank=True, related_name="publications", verbose_name="연구 분야")
    project = models.ForeignKey(
        Project, on_delete=models.SET_NULL, null=True, blank=True, related_name="publications",
        verbose_name="관련 과제",
    )
    featured = models.BooleanField("대표 논문", default=False)

    objects = PublicationQuerySet.as_manager()

    class Meta:
        verbose_name = "논문·특허"
        verbose_name_plural = "논문·특허"
        ordering = ["-published", "-id"]

    def __str__(self):
        return self.title

    @property
    def year(self):
        return self.published.year

    @property
    def doi_url(self):
        return f"https://doi.org/{self.doi}" if self.doi else ""

    @property
    def link(self):
        return self.url or self.doi_url or (self.pdf.url if self.pdf else "")

    @property
    def link_label(self):
        if self.doi:
            return "DOI"
        if self.pdf and not self.url:
            return "PDF"
        return "링크" if self.url else "목록"

    @property
    def is_presentation(self):
        return self.kind in self.PRESENTATION_KINDS

    def author_list(self, people=None):
        """저자 목록. 연구실 구성원이면 해당 Person을 함께 돌려준다."""
        if people is None:
            people = Person.objects.all()
        lookup = {}
        for person in people:
            for variant in person.name_variants():
                lookup.setdefault(variant, person)
        result = []
        for raw in re.split(r"\s*(?:,|;|&|\band\b)\s*", self.authors, flags=re.IGNORECASE):
            name = raw.strip()
            if name:
                result.append({"name": name, "person": lookup.get(normalize_name(name))})
        return result
