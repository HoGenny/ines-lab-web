from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Post


def published(kind):
    return Post.objects.filter(published=True, kind=kind)


def notice_list(request):
    notices = published(Post.Kind.NOTICE).select_related("author").order_by("-pinned", "-date", "-id")
    page = Paginator(notices, 5).get_page(request.GET.get("page"))
    start = max(page.number - 2, 1)
    end = min(start + 4, page.paginator.num_pages)
    return render(request, "news/notice_list.html", {
        "notices": page.object_list,
        "page_obj": page,
        "paginator": page.paginator,
        "custom_range": range(start, end + 1),
    })


def notice_detail(request, pk):
    notices = published(Post.Kind.NOTICE)
    notice = get_object_or_404(
        notices.select_related("author").prefetch_related("images", "attachments"), pk=pk
    )
    return render(request, "news/notice_detail.html", {
        "notice": notice,
        "prev_notice": notices.filter(pk__lt=notice.pk).order_by("-pk").first(),
        "next_notice": notices.filter(pk__gt=notice.pk).order_by("pk").first(),
    })


def award_list(request):
    awards = published(Post.Kind.AWARD).prefetch_related("people", "images")
    return render(request, "news/award_list.html", {"award_list": awards})


def gallery(request):
    items = published(Post.Kind.EVENT).prefetch_related("images")
    return render(request, "news/gallery.html", {"gallery": items})
