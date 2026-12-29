from django.contrib import admin
from .models import Course, CourseSection, CourseTopic, LearningResource, Lesson


class CourseSectionInline(admin.TabularInline):
    model = CourseSection
    extra = 0
    show_change_link = True


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "difficulty", "publication_status", "updated_at")
    list_filter = ("difficulty", "publication_status")
    search_fields = ("title", "short_description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseSectionInline]


@admin.register(CourseSection)
class CourseSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "display_order")
    list_filter = ("course",)


@admin.register(CourseTopic)
class CourseTopicAdmin(admin.ModelAdmin):
    list_display = ("title", "section", "display_order")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "lesson_type", "publication_status", "display_order")
    list_filter = ("lesson_type", "publication_status")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(LearningResource)
class LearningResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "resource_type", "external_url", "created_at")
