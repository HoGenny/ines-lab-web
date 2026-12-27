from apps.news.models import Post

from .models import LabInfo


def lab(request):
    # 관리자 화면에는 쓰이지 않으므로 조회하지 않는다.
    if request.path.startswith("/admin/"):
        return {}
    return {
        "lab": LabInfo.load(),
        # 활동 사진이 하나도 없으면 메뉴에서 Gallery를 숨긴다. (주소는 그대로 열린다)
        "show_gallery": request.path.startswith("/gallery/")
        or Post.objects.filter(published=True, kind=Post.Kind.EVENT).exists(),
    }
