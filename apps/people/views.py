from django.db.models import Case, IntegerField, Prefetch, When
from django.shortcuts import render

from .models import Person, ProfileEntry


# 목록에서는 대학원 과정을 한 묶음으로 보여 준다. 카드에 과정이 따로 표시된다.
GROUP_LABELS = {
    Person.Role.POSTDOC: "Researchers",
    Person.Role.STAFF: "Staff",
    Person.Role.PHD: "Graduate Students",
    Person.Role.MS_PHD: "Graduate Students",
    Person.Role.MS: "Graduate Students",
    Person.Role.BS_MS: "Graduate Students",
    Person.Role.UNDERGRAD: "Undergraduate Researchers",
}


def role_order():
    return Case(
        *[When(role=role, then=i) for i, role in enumerate(Person.ROLE_ORDER)],
        output_field=IntegerField(),
    )


def people_list(request):
    current = (
        Person.objects.filter(status=Person.Status.CURRENT)
        .exclude(role=Person.Role.PROFESSOR)
        .annotate(role_rank=role_order())
        .order_by("role_rank", "order", "start_year", "name")
    )
    groups = []
    for person in current:
        label = GROUP_LABELS.get(person.role, person.get_role_display())
        if not groups or groups[-1]["label"] != label:
            groups.append({"label": label, "people": []})
        groups[-1]["people"].append(person)
    alumni = Person.objects.filter(status=Person.Status.ALUMNI).order_by("-end_year", "name")
    context = {
        "professor": Person.objects.filter(role=Person.Role.PROFESSOR, status=Person.Status.CURRENT).first(),
        "groups": groups,
        "alumni": alumni,
    }
    return render(request, "people/list.html", context)


def professor(request):
    person = (
        Person.objects.filter(role=Person.Role.PROFESSOR)
        .prefetch_related(Prefetch("entries", queryset=ProfileEntry.objects.order_by("order", "pk")))
        .first()
    )
    entries = {}
    if person:
        for entry in person.entries.all():
            entries.setdefault(entry.get_kind_display(), []).append(entry)
    return render(request, "people/professor.html", {"person": person, "entries": entries})
