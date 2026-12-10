from django.contrib import admin
from django.utils.html import format_html

from .models import Person, ProfileEntry


class ProfileEntryInline(admin.TabularInline):
    model = ProfileEntry
    extra = 1


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["thumb", "__str__", "role", "status", "team", "start_year", "order"]
    list_display_links = ["thumb", "__str__"]
    list_editable = ["status", "order"]
    list_filter = ["status", "role", "team"]
    search_fields = ["name", "name_ko", "email", "author_aliases"]
    prepopulated_fields = {"slug": ["name"]}
    inlines = [ProfileEntryInline]
    fieldsets = [
        ("기본", {"fields": ["name", "name_ko", "slug", "photo", "role", "title", "status", "team", "order"]}),
        ("소개", {"fields": ["department", "specialty", "interests", "research_fields", "bio", "motto"]}),
        ("연락처·링크", {"fields": ["email", "show_email", "phone", "office", "website", "github", "scholar"]}),
        ("기간", {"fields": ["start_year", "end_year", "current_position"]}),
        ("논문 저자 매칭", {"fields": ["author_aliases"], "classes": ["collapse"]}),
    ]

    @admin.display(description="사진")
    def thumb(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="width:36px;height:36px;object-fit:cover;border-radius:50%">', obj.photo.url)
        return "—"
