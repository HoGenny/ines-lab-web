from django.contrib import admin

from .models import Post, PostAttachment, PostImage


class PostImageInline(admin.TabularInline):
    model = PostImage
    extra = 1


class PostAttachmentInline(admin.TabularInline):
    model = PostAttachment
    extra = 0


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "date", "pinned", "published"]
    list_editable = ["pinned", "published"]
    list_filter = ["kind", "team", "published"]
    search_fields = ["title", "summary", "body"]
    date_hierarchy = "date"
    autocomplete_fields = ["author", "people"]
    inlines = [PostImageInline, PostAttachmentInline]
    fieldsets = [
        (None, {"fields": ["kind", "team", "title", "date", "author", "summary", "body", "cover"]}),
        ("관련", {"fields": ["people", "link"]}),
        ("표시", {"fields": ["pinned", "published"]}),
    ]
