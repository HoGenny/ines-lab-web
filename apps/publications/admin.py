from django.contrib import admin

from .models import Publication


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "venue", "published", "domestic", "featured"]
    list_editable = ["featured"]
    list_filter = ["kind", "domestic", "team", "areas"]
    search_fields = ["title", "authors", "venue", "doi"]
    date_hierarchy = "published"
    autocomplete_fields = ["project"]
    filter_horizontal = ["areas"]
    fieldsets = [
        (None, {"fields": ["kind", "domestic", "team", "title", "authors", "venue", "details", "published"]}),
        ("링크·파일", {"fields": ["doi", "url", "pdf"]}),
        ("분류", {"fields": ["areas", "project", "featured"]}),
    ]
