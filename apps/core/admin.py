from django.contrib import admin

from .models import LabInfo

admin.site.site_header = "iNES Lab 관리자"
admin.site.site_title = "iNES Lab 관리자"
admin.site.index_title = "사이트 내용 관리"


@admin.register(LabInfo)
class LabInfoAdmin(admin.ModelAdmin):
    fieldsets = [
        ("기본", {"fields": ["name", "full_name", "tagline", "intro", "hero_image"]}),
        ("연락처", {"fields": ["university", "address", "room", "email", "phone", "map_url"]}),
        ("모집", {"fields": ["recruiting"]}),
    ]

    def has_add_permission(self, request):
        return not LabInfo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
