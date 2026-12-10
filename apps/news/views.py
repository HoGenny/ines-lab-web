from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Post


def published(kind):
    return Post.objects.filter(published=True, kind=kind)


def notice_list(request):
    page = Paginator(published(Post.Kind.NOTICE).select_related("author"), 10).get_page(request.GET.get("page"))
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
    # 목록은 최신순이므로 '이전 글'은 더 오래된 글
    older = notices.filter(date__lt=notice.date) | notices.filter(date=notice.date, pk__lt=notice.pk)
    newer = notices.filter(date__gt=notice.date) | notices.filter(date=notice.date, pk__gt=notice.pk)
    return render(request, "news/notice_detail.html", {
        "notice": notice,
        "prev_notice": older.order_by("-date", "-pk").first(),
        "next_notice": newer.order_by("date", "pk").first(),
    })


def award_list(request):
    awards = published(Post.Kind.AWARD).prefetch_related("people", "images")
    return render(request, "news/award_list.html", {"award_list": awards})


def gallery(request):
    items = published(Post.Kind.EVENT).prefetch_related("images")
    return render(request, "news/gallery.html", {"gallery": items})
