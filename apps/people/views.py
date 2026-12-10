from django.db.models import Case, IntegerField, Q, When
from django.shortcuts import render

from apps.core.models import Team
from apps.research.models import Project

from .models import Person
from .services import attach_recent_publications

SECTIONS = ["professor", "students", "alumni"]
ADVISOR_ROLES = [Person.Role.PROFESSOR, Person.Role.CO_ADVISOR]


def role_order():
    return Case(
        *[When(role=role, then=i) for i, role in enumerate(Person.ROLE_ORDER)],
        output_field=IntegerField(),
    )


def members(request):
    section = request.GET.get("section", "professor")
    if section not in SECTIONS:
        section = "professor"
    team = request.GET.get("team", "all")
    if team not in Team.values:
        team = "all"

    people = Person.objects.prefetch_related("entries").annotate(role_rank=role_order())
    if team != "all":
        # 팀이 비어 있는 사람(교수님 등)은 어느 팀에서나 보인다.
        people = people.filter(Q(team=team) | Q(team=""))

    context = {"members_section": section, "selected_team": team}
    if section == "professor":
        advisors = people.filter(role=Person.Role.PROFESSOR, status=Person.Status.CURRENT).order_by("order")
        co_advisors = people.filter(role=Person.Role.CO_ADVISOR, status=Person.Status.CURRENT).order_by("order")
        pub_team = None if team == "all" else team
        advisors = attach_recent_publications(advisors, team=pub_team)
        co_advisors = attach_recent_publications(co_advisors, team=pub_team)
        projects = Project.objects.all()
        if team != "all":
            projects = projects.filter(team=team)
        context.update({"advisors": advisors, "co_advisors": co_advisors, "recent_projects": projects.order_by("-start_date", "-id")[:5]})
    elif section == "students":
        current = people.filter(status=Person.Status.CURRENT).exclude(role__in=ADVISOR_ROLES)
        context["current_members"] = attach_recent_publications(
            current.order_by("role_rank", "order", "name"), limit=3, team=None if team == "all" else team)
    else:
        alumni = people.filter(status=Person.Status.ALUMNI).order_by("role_rank", "order", "name")
        context["alumni_members"] = attach_recent_publications(
            alumni, limit=3, team=None if team == "all" else team)
    return render(request, "people/members.html", context)
