from django.contrib import admin

from .models import AcademicProgramme, ProgrammeNode, ProgrammeNodeCourse


class ProgrammeNodeCourseInline(admin.TabularInline):
    model = ProgrammeNodeCourse
    extra = 0


@admin.register(AcademicProgramme)
class AcademicProgrammeAdmin(admin.ModelAdmin):
    list_display = ["title", "qualification_type", "publication_status", "updated_at"]
    list_filter = ["qualification_type", "publication_status"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ("title",)}


@admin.register(ProgrammeNode)
class ProgrammeNodeAdmin(admin.ModelAdmin):
    list_display = ["title", "node_type", "programme", "parent", "display_order"]
    list_filter = ["programme", "node_type"]
    search_fields = ["title", "node_type"]
    inlines = [ProgrammeNodeCourseInline]
