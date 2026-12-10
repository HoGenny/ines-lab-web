from django.shortcuts import render

from apps.core.models import Team

from .models import Publication


def publication_list(request):
    section = request.GET.get("section", "papers")
    if section not in ("papers", "presentation"):
        section = "papers"
    team = request.GET.get("team", "all")
    if team not in Team.values:
        team = "all"

    items = Publication.objects.all()
    if section == "presentation":
        items = items.filter(kind__in=Publication.PRESENTATION_KINDS)
    else:
        items = items.exclude(kind__in=Publication.PRESENTATION_KINDS)
    if team != "all":
        items = items.filter(team=team)

    by_year = {}
    for pub in items:
        by_year.setdefault(pub.year, []).append(pub)
    return render(request, "publications/publication_list.html", {
        "publications_by_year": by_year,
        "publication_count": len(items),
        "publication_section": section,
        "selected_team": team,
    })
