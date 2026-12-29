from django.core.exceptions import ValidationError
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.db.models import Q
from django.utils.text import slugify

from courses.models import Course


class AcademicProgramme(models.Model):
    """A qualification whose structure is configured with ProgrammeNode rows."""

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField()
    qualification_type = models.CharField(max_length=100)
    learning_objectives = models.JSONField(default=list, blank=True)
    duration = models.PositiveIntegerField(
        help_text="Expected duration in months.", default=0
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
        related_query_name="programme_progress",
    )

    class Meta:
        ordering = ["title"]
        indexes = [
            models.Index(fields=["publication_status", "qualification_type"]),
            models.Index(fields=["title"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def clean(self):
        if not self.qualification_type.strip():
            raise ValidationError(
                {"qualification_type": "Qualification type is required."}
            )
        if not isinstance(self.learning_objectives, list):
            raise ValidationError(
                {"learning_objectives": "Learning objectives must be a list."}
            )

    def __str__(self):
        return self.title


class ProgrammeNode(models.Model):
    """One configurable level in an unlimited-depth programme hierarchy."""

    programme = models.ForeignKey(
        AcademicProgramme, related_name="nodes", on_delete=models.CASCADE
    )
    parent = models.ForeignKey(
        "self",
        related_name="children",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=180)
    node_type = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="programme_node_progress",
    )

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["programme", "display_order"],
                condition=Q(parent__isnull=True),
                name="unique_root_node_order_per_programme",
            ),
            models.UniqueConstraint(
                fields=["programme", "parent", "display_order"],
                condition=Q(parent__isnull=False),
                name="unique_child_node_order_per_parent",
            ),
        ]
        indexes = [
            models.Index(fields=["programme", "parent", "display_order"]),
            models.Index(fields=["node_type"]),
        ]

    def clean(self):
        if self.parent_id and self.programme_id:
            if self.parent.programme_id != self.programme_id:
                raise ValidationError(
                    {"parent": "A parent node must belong to the same programme."}
                )
            ancestor = self.parent
            visited_ids = set()
            while ancestor:
                if ancestor.pk in visited_ids:
                    raise ValidationError({"parent": "The existing tree contains a cycle."})
                visited_ids.add(ancestor.pk)
                if self.pk and ancestor.pk == self.pk:
                    raise ValidationError(
                        {"parent": "A node cannot be nested inside itself or a descendant."}
                    )
                ancestor = ancestor.parent
        if not self.node_type.strip():
            raise ValidationError({"node_type": "Node type is required."})

    def __str__(self):
        return f"{self.node_type}: {self.title}"


class ProgrammeNodeCourse(models.Model):
    """Links a reusable course to one programme node without copying content."""

    node = models.ForeignKey(
        ProgrammeNode, related_name="course_links", on_delete=models.CASCADE
    )
    course = models.ForeignKey(
        Course, related_name="programme_links", on_delete=models.PROTECT
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["node", "course"],
                name="unique_course_per_programme_node",
            ),
            models.UniqueConstraint(
                fields=["node", "display_order"],
                name="unique_course_order_per_programme_node",
            ),
        ]
        indexes = [models.Index(fields=["node", "display_order"])]

    def __str__(self):
        return f"{self.node}: {self.course.title}"
