"""구성원별 최근 논문·발표를 저자 이름으로 찾아 붙인다."""

from apps.publications.models import Publication


def attach_recent_publications(people, limit=5):
    people = list(people)
    if not people:
        return people
    for person in people:
        person.recent_papers = []
        person.recent_presentations = []
    for pub in Publication.objects.order_by("-published"):
        seen = set()
        for author in pub.author_list(people):
            person = author["person"]
            if person is None or person.pk in seen:
                continue
            seen.add(person.pk)
            bucket = person.recent_presentations if pub.is_presentation else person.recent_papers
            if len(bucket) < limit:
                bucket.append(pub)
    return people
