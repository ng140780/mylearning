from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models


class LessonNote(models.Model):
    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="lesson_notes",
        on_delete=models.CASCADE,
    )
    lesson = models.ForeignKey(
        "courses.Lesson",
        related_name="learner_notes",
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=180, blank=True)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["learner", "-updated_at"]),
            models.Index(fields=["learner", "lesson"]),
        ]

    def __str__(self):
        return self.title or f"Note for {self.lesson.title}"


class Bookmark(models.Model):
    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="bookmarks",
        on_delete=models.CASCADE,
    )
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["learner", "content_type", "object_id"],
                name="unique_learner_content_bookmark",
            )
        ]
        indexes = [
            models.Index(fields=["learner", "content_type", "object_id"]),
        ]

    def clean(self):
        if self.content_type_id:
            model_class = self.content_type.model_class()
            if model_class and model_class.__name__ not in {
                "Lesson",
                "Course",
                "LearningResource",
            }:
                raise ValidationError(
                    {"content_type": "This learning object cannot be bookmarked."}
                )


class LearningScheduleItem(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="learning_schedule",
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=180)
    notes = models.TextField(blank=True)
    target_date = models.DateField()
    planned_minutes = models.PositiveIntegerField(default=30)
    actual_minutes = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED,
    )
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    object_id = models.PositiveBigIntegerField(null=True, blank=True)
    content_object = GenericForeignKey("content_type", "object_id")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["target_date", "-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(content_type__isnull=True, object_id__isnull=True)
                    | models.Q(content_type__isnull=False, object_id__isnull=False)
                ),
                name="schedule_target_complete_or_empty",
            )
        ]
        indexes = [
            models.Index(fields=["learner", "target_date", "status"]),
        ]

    def clean(self):
        if (self.content_type_id is None) != (self.object_id is None):
            raise ValidationError("Choose both a target type and target object.")
