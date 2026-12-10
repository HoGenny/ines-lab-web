from django.db.models import Q
from django.shortcuts import render

from apps.people.models import Person

from .models import Publication


def publication_list(request):
    kind = request.GET.get("kind", "")
    year = request.GET.get("year", "")
    query = request.GET.get("q", "").strip()
    items = Publication.objects.all()
    if kind in Publication.Kind.values:
        items = items.filter(kind=kind)
    if year.isdigit():
        items = items.filter(published__year=int(year))
    if query:
        items = items.filter(Q(title__icontains=query) | Q(authors__icontains=query) | Q(venue__icontains=query))

    people = list(Person.objects.all())
    by_year = []
    for pub in items:
        pub.author_entries = pub.author_list(people)
        if not by_year or by_year[-1]["year"] != pub.year:
            by_year.append({"year": pub.year, "items": []})
        by_year[-1]["items"].append(pub)

    years = sorted({d.year for d in Publication.objects.dates("published", "year")}, reverse=True)
    counts = {k: Publication.objects.filter(kind=k).count() for k in Publication.Kind.values}
    context = {
        "by_year": by_year,
        "total": items.count(),
        "kind": kind,
        "year": year,
        "query": query,
        "years": years,
        "kinds": [(value, label, counts[value]) for value, label in Publication.Kind.choices if counts[value]],
    }
    return render(request, "publications/list.html", context)
