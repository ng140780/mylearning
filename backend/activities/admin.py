from django.contrib import admin

from .models import (
    ActivityPlacement,
    ActivitySubmission,
    Assessment,
    AssessmentComponent,
    LearningActivity,
    ProgressRecord,
    QuizAnswer,
    QuizAttempt,
    QuizConfiguration,
    QuizQuestion,
    SubmissionFile,
)


class ActivityPlacementInline(admin.TabularInline):
    model = ActivityPlacement
    extra = 0


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 0


class AssessmentComponentInline(admin.TabularInline):
    model = AssessmentComponent
    extra = 0


@admin.register(LearningActivity)
class LearningActivityAdmin(admin.ModelAdmin):
    list_display = ["title", "activity_type", "publication_status", "due_at"]
    list_filter = ["activity_type", "publication_status"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ActivityPlacementInline]


@admin.register(QuizConfiguration)
class QuizConfigurationAdmin(admin.ModelAdmin):
    list_display = ["activity", "pass_mark", "randomize_question_order"]
    inlines = [QuizQuestionInline]


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ["activity", "maximum_marks", "pass_mark"]
    inlines = [AssessmentComponentInline]


@admin.register(ActivitySubmission)
class ActivitySubmissionAdmin(admin.ModelAdmin):
    list_display = ["activity", "learner", "attempt_number", "status", "score"]
    list_filter = ["status", "activity__activity_type"]
    search_fields = ["activity__title", "learner__username"]


admin.site.register([QuizAttempt, QuizAnswer, SubmissionFile, ProgressRecord])
