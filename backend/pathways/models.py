from django.core.exceptions import ValidationError
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.utils.text import slugify

from config.validators import validate_public_image_size

from courses.models import Course


class LearningPathway(models.Model):
    """A reusable, ordered learning journey made from canonical courses."""

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=320, blank=True)
    thumbnail = models.ImageField(
        upload_to="pathway-thumbnails/",
        blank=True,
        validators=[validate_public_image_size],
    )
    learning_objectives = models.JSONField(default=list, blank=True)
    difficulty = models.CharField(
        max_length=20, choices=Difficulty.choices, default=Difficulty.BEGINNER
    )
    estimated_duration = models.PositiveIntegerField(
        help_text="Estimated total learning time in minutes.", default=0
    )
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    courses = models.ManyToManyField(
        Course, through="PathwayCourse", related_name="learning_pathways"
    )
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="pathway_progress",
    )

    class Meta:
        ordering = ["title"]
        indexes = [
            models.Index(fields=["publication_status", "difficulty"]),
            models.Index(fields=["title"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def clean(self):
        if not isinstance(self.learning_objectives, list):
            raise ValidationError(
                {"learning_objectives": "Learning objectives must be a list."}
            )

    def __str__(self):
        return self.title


class PathwayStage(models.Model):
    """Optional named grouping within a pathway; courses can also be unstaged."""

    pathway = models.ForeignKey(
        LearningPathway, related_name="stages", on_delete=models.CASCADE
    )
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["pathway", "display_order"],
                name="unique_stage_order_per_pathway",
            )
        ]
        indexes = [models.Index(fields=["pathway", "display_order"])]

    def __str__(self):
        return f"{self.pathway.title}: {self.title}"


class PathwayCourse(models.Model):
    """A reference to a course, with ordering and optional stage scoped to path."""

    pathway = models.ForeignKey(
        LearningPathway, related_name="course_links", on_delete=models.CASCADE
    )
    course = models.ForeignKey(
        Course, related_name="pathway_links", on_delete=models.PROTECT
    )
    stage = models.ForeignKey(
        PathwayStage,
        related_name="course_links",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    display_order = models.PositiveIntegerField(default=0)
    required = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["pathway", "course"],
                name="unique_course_per_pathway",
            ),
            models.UniqueConstraint(
                fields=["pathway", "display_order"],
                name="unique_course_order_per_pathway",
            ),
        ]
        indexes = [models.Index(fields=["pathway", "display_order"])]

    def clean(self):
        if self.stage_id and self.pathway_id and self.stage.pathway_id != self.pathway_id:
            raise ValidationError({"stage": "The stage must belong to this pathway."})

    def __str__(self):
        return f"{self.pathway.title}: {self.course.title}"
