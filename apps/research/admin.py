from django.contrib import admin

from .models import FundingAgency, Project, ProjectImage, ResearchArea


@admin.register(ResearchArea)
class ResearchAreaAdmin(admin.ModelAdmin):
    list_display = ["title", "team", "order"]
    list_editable = ["order"]
    list_filter = ["team"]
    prepopulated_fields = {"slug": ["title"]}


@admin.register(FundingAgency)
class FundingAgencyAdmin(admin.ModelAdmin):
    list_display = ["name", "short_name"]
    search_fields = ["name", "short_name"]


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "team", "agency", "start_date", "end_date", "featured"]
    list_editable = ["featured"]
    list_filter = ["team", "agency", "areas"]
    search_fields = ["title", "summary", "keywords", "code"]
    prepopulated_fields = {"slug": ["title"]}
    autocomplete_fields = ["lead", "members", "agency"]
    filter_horizontal = ["areas"]
    inlines = [ProjectImageInline]
    fieldsets = [
        ("기본", {"fields": ["title", "slug", "team", "summary", "description", "cover", "featured"]}),
        ("기간·지원", {"fields": ["start_date", "end_date", "agency", "program", "code"]}),
        ("사람·분야", {"fields": ["lead", "members", "areas", "keywords"]}),
        ("링크", {"fields": ["github_url", "paper_url", "other_url"]}),
    ]
