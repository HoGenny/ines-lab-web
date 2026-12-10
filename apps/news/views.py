from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Post, PostImage


def post_list(request):
    kind = request.GET.get("kind", "")
    posts = Post.objects.filter(published=True).prefetch_related("images")
    if kind in Post.Kind.values:
        posts = posts.filter(kind=kind)
    page = Paginator(posts, 12).get_page(request.GET.get("page"))
    return render(
        request, "news/list.html", {"page": page, "kind": kind, "kinds": Post.Kind.choices}
    )


def post_detail(request, pk):
    post = get_object_or_404(
        Post.objects.filter(published=True).prefetch_related("images", "attachments", "people"), pk=pk
    )
    others = Post.objects.filter(published=True).exclude(pk=post.pk)[:3]
    return render(request, "news/detail.html", {"post": post, "others": others})


def gallery(request):
    images = PostImage.objects.filter(post__published=True).select_related("post").order_by("-post__date", "order")
    page = Paginator(images, 24).get_page(request.GET.get("page"))
    return render(request, "news/gallery.html", {"page": page})
