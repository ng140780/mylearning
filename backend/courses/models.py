from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


class Course(models.Model):
    """Reusable canonical course content.

    A course is intentionally independent of pathways and programmes. Those
    later features will link to this record instead of copying its sections,
    lessons or resources.
    """

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=320)
    thumbnail = models.ImageField(upload_to="course-thumbnails/", blank=True)
    difficulty = models.CharField(
        max_length=20, choices=Difficulty.choices, default=Difficulty.BEGINNER
    )
    learning_objectives = models.JSONField(default=list, blank=True)
    estimated_duration = models.PositiveIntegerField(
        help_text="Estimated learning duration in minutes."
    )
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="course_progress",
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


class CourseSection(models.Model):
    """A top-level ordered section inside a course."""

    course = models.ForeignKey(
        Course, related_name="sections", on_delete=models.CASCADE
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="section_progress",
    )

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "display_order"],
                name="unique_section_order_per_course",
            )
        ]
        indexes = [models.Index(fields=["course", "display_order"])]

    def __str__(self):
        return f"{self.course.title}: {self.title}"


class CourseTopic(models.Model):
    """A thematic topic inside a course section."""

    section = models.ForeignKey(
        CourseSection, related_name="topics", on_delete=models.CASCADE
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="topic_progress",
    )

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["section", "display_order"],
                name="unique_topic_order_per_section",
            )
        ]
        indexes = [models.Index(fields=["section", "display_order"])]

    def __str__(self):
        return f"{self.section.title}: {self.title}"


class Lesson(models.Model):
    """A text, video or mixed lesson inside a topic."""

    class LessonType(models.TextChoices):
        TEXT = "text", "Text"
        VIDEO = "video", "Video"
        MIXED = "mixed", "Mixed"

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    topic = models.ForeignKey(CourseTopic, related_name="lessons", on_delete=models.CASCADE)
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180)
    description = models.TextField(blank=True)
    lesson_type = models.CharField(
        max_length=20, choices=LessonType.choices, default=LessonType.TEXT
    )
    content = models.JSONField(
        default=list,
        blank=True,
        help_text="Ordered structured content blocks for text and mixed lessons.",
    )
    video_url = models.URLField(blank=True)
    duration = models.PositiveIntegerField(
        help_text="Lesson duration in minutes.", default=0
    )
    display_order = models.PositiveIntegerField(default=0)
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="lesson_progress",
    )

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["topic", "display_order"],
                name="unique_lesson_order_per_topic",
            ),
            models.UniqueConstraint(
                fields=["topic", "slug"],
                name="unique_lesson_slug_per_topic",
            ),
        ]
        indexes = [
            models.Index(fields=["topic", "display_order"]),
            models.Index(fields=["publication_status"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def clean(self):
        if not isinstance(self.content, list):
            raise ValidationError({"content": "Lesson content must be a list."})

    def __str__(self):
        return self.title


class LearningResource(models.Model):
    """A file or external resource attached to a course or nested content."""

    class ResourceType(models.TextChoices):
        DOCUMENT = "document", "Document"
        VIDEO = "video", "Video"
        LINK = "link", "Link"
        IMAGE = "image", "Image"
        CODE = "code", "Code"

    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    resource_type = models.CharField(
        max_length=20, choices=ResourceType.choices, default=ResourceType.DOCUMENT
    )
    file = models.FileField(upload_to="learning-resources/", blank=True)
    external_url = models.URLField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey("content_type", "object_id")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
            models.Index(fields=["resource_type"]),
        ]
        ordering = ["title"]

    def clean(self):
        if not self.file and not self.external_url:
            raise ValidationError(
                "Provide either an uploaded file or an external URL."
            )
        if not isinstance(self.metadata, dict):
            raise ValidationError({"metadata": "Metadata must be an object."})

    def __str__(self):
        return self.title
