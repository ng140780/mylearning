from django.contrib import admin

from .models import LearningPathway, PathwayCourse, PathwayStage


class PathwayCourseInline(admin.TabularInline):
    model = PathwayCourse
    extra = 0


class PathwayStageInline(admin.TabularInline):
    model = PathwayStage
    extra = 0


@admin.register(LearningPathway)
class LearningPathwayAdmin(admin.ModelAdmin):
    list_display = ["title", "difficulty", "publication_status", "updated_at"]
    list_filter = ["difficulty", "publication_status"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [PathwayStageInline, PathwayCourseInline]
