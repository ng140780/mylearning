from decimal import Decimal
from pathlib import Path
from uuid import uuid4
import zipfile

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.core.validators import FileExtensionValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.deconstruct import deconstructible
from PIL import Image, UnidentifiedImageError

from courses.models import Course, CourseSection, CourseTopic, Lesson
from pathways.models import LearningPathway
from programmes.models import AcademicProgramme, ProgrammeNode


MAX_SUBMISSION_FILE_BYTES = 10 * 1024 * 1024
ALLOWED_SUBMISSION_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
    ".zip",
    ".html",
    ".css",
    ".js",
    ".py",
    ".png",
    ".jpg",
    ".jpeg",
}


@deconstructible
class PrivateSubmissionStorage(FileSystemStorage):
    """Keep learner submissions outside Django's public media directory."""

    def __init__(self):
        super().__init__(location=settings.PRIVATE_MEDIA_ROOT)


def submission_file_upload_path(instance, filename):
    extension = Path(filename).suffix.lower()
    return f"activity-submissions/{uuid4().hex}{extension}"


class LearningActivity(models.Model):
    """Canonical activity content; placements attach it to learning structures."""

    class ActivityType(models.TextChoices):
        QUIZ = "quiz", "Quiz"
        ASSIGNMENT = "assignment", "Assignment"
        PROJECT = "project", "Practical project"
        ASSESSMENT = "assessment", "Assessment"

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    activity_type = models.CharField(max_length=20, choices=ActivityType.choices)
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    available_from = models.DateTimeField(null=True, blank=True)
    available_until = models.DateTimeField(null=True, blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    completion_requirements = models.JSONField(default=dict, blank=True)
    requirements = models.JSONField(default=list, blank=True)
    maximum_attempts = models.PositiveIntegerField(default=0)
    allow_late_submission = models.BooleanField(default=False)
    maximum_marks = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    learning_progress = GenericRelation(
        "activities.ProgressRecord",
        related_query_name="activity_progress",
    )

    class Meta:
        ordering = ["title", "id"]
        indexes = [
            models.Index(fields=["activity_type", "publication_status"]),
            models.Index(fields=["available_from", "available_until"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(maximum_marks__gte=0),
                name="activity_max_marks_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(maximum_attempts__gte=0),
                name="activity_attempts_nonnegative",
            ),
        ]

    def clean(self):
        if self.available_from and self.available_until:
            if self.available_from >= self.available_until:
                raise ValidationError(
                    {"available_until": "Availability must end after it starts."}
                )
        if not isinstance(self.requirements, list):
            raise ValidationError({"requirements": "Requirements must be a list."})
        if not isinstance(self.completion_requirements, dict):
            raise ValidationError(
                {"completion_requirements": "Completion rules must be an object."}
            )
        if self.activity_type == self.ActivityType.QUIZ:
            if not hasattr(self, "quiz_configuration"):
                return
        elif hasattr(self, "quiz_configuration"):
            raise ValidationError(
                {"activity_type": "Only quiz activities can have quiz settings."}
            )
        if self.activity_type == self.ActivityType.ASSESSMENT:
            if not hasattr(self, "assessment"):
                return
        elif hasattr(self, "assessment"):
            raise ValidationError(
                {"activity_type": "Only assessment activities can have components."}
            )

    def is_available(self, at=None):
        now = at or timezone.now()
        return (
            self.publication_status == self.PublicationStatus.PUBLISHED
            and (self.available_from is None or self.available_from <= now)
            and (self.available_until is None or self.available_until >= now)
        )

    def __str__(self):
        return self.title


class ActivityPlacement(models.Model):
    """An activity's relationship-specific context, order, and completion rule."""

    activity = models.ForeignKey(
        LearningActivity, related_name="placements", on_delete=models.CASCADE
    )
    course = models.ForeignKey(
        Course, related_name="activity_placements", null=True, blank=True,
        on_delete=models.CASCADE,
    )
    lesson = models.ForeignKey(
        Lesson, related_name="activity_placements", null=True, blank=True,
        on_delete=models.CASCADE,
    )
    programme_node = models.ForeignKey(
        ProgrammeNode, related_name="activity_placements", null=True, blank=True,
        on_delete=models.CASCADE,
    )
    display_order = models.PositiveIntegerField(default=0)
    required = models.BooleanField(default=True)
    weight_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0"),
        validators=[MaxValueValidator(100)],
    )

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(course__isnull=False, lesson__isnull=True, programme_node__isnull=True)
                    | Q(course__isnull=True, lesson__isnull=False, programme_node__isnull=True)
                    | Q(course__isnull=True, lesson__isnull=True, programme_node__isnull=False)
                ),
                name="activity_placement_exactly_one_parent",
            ),
            models.UniqueConstraint(
                fields=["activity", "course"],
                condition=Q(course__isnull=False),
                name="unique_activity_course_placement",
            ),
            models.UniqueConstraint(
                fields=["activity", "lesson"],
                condition=Q(lesson__isnull=False),
                name="unique_activity_lesson_placement",
            ),
            models.UniqueConstraint(
                fields=["activity", "programme_node"],
                condition=Q(programme_node__isnull=False),
                name="unique_activity_node_placement",
            ),
            models.CheckConstraint(
                condition=Q(weight_percent__gte=0) & Q(weight_percent__lte=100),
                name="activity_placement_weight_within_range",
            ),
        ]

    def clean(self):
        selected = sum(
            value is not None
            for value in (self.course_id, self.lesson_id, self.programme_node_id)
        )
        if selected != 1:
            raise ValidationError(
                "Choose exactly one course, lesson, or programme node placement."
            )
        if self.lesson_id:
            lesson_course = self.lesson.topic.section.course_id
            if not self.course_id and self.programme_node_id is None:
                return
            if self.course_id and self.course_id != lesson_course:
                raise ValidationError(
                    {"course": "The selected course must contain this lesson."}
                )


class QuizConfiguration(models.Model):
    activity = models.OneToOneField(
        LearningActivity, related_name="quiz_configuration", on_delete=models.CASCADE
    )
    pass_mark = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0")
    )
    randomize_question_order = models.BooleanField(default=False)
    randomize_answer_options = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(pass_mark__gte=0),
                name="quiz_pass_mark_nonnegative",
            )
        ]

    def clean(self):
        if self.activity_id and self.activity.activity_type != LearningActivity.ActivityType.QUIZ:
            raise ValidationError({"activity": "Quiz settings require a quiz activity."})


class QuizQuestion(models.Model):
    class QuestionType(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple choice"
        TRUE_FALSE = "true_false", "True or false"
        SHORT_ANSWER = "short_answer", "Short answer"

    quiz = models.ForeignKey(
        QuizConfiguration, related_name="questions", on_delete=models.CASCADE
    )
    prompt = models.TextField()
    question_type = models.CharField(max_length=24, choices=QuestionType.choices)
    explanation = models.TextField(blank=True)
    answer_options = models.JSONField(default=list, blank=True)
    correct_answer = models.JSONField()
    marks = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("1")
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["quiz", "display_order"], name="unique_question_order_per_quiz"
            ),
            models.CheckConstraint(
                condition=Q(marks__gt=0), name="quiz_question_marks_positive"
            ),
        ]

    def clean(self):
        if self.question_type == self.QuestionType.MULTIPLE_CHOICE:
            options = self.answer_options
            if (
                not isinstance(options, list)
                or len(options) < 2
                or any(
                    not isinstance(option, dict)
                    or not isinstance(option.get("id"), str)
                    or not option["id"].strip()
                    or not isinstance(option.get("text"), str)
                    or not option["text"].strip()
                    for option in options
                )
            ):
                raise ValidationError(
                    {"answer_options": "Multiple-choice options need unique ids and text."}
                )
            option_ids = [option["id"] for option in options]
            if len(set(option_ids)) != len(option_ids):
                raise ValidationError({"answer_options": "Option ids must be unique."})
            correct = self.correct_answer
            if (
                not isinstance(correct, list)
                or not correct
                or not all(item in option_ids for item in correct)
                or len(set(correct)) != len(correct)
            ):
                raise ValidationError(
                    {"correct_answer": "Select one or more valid option ids."}
                )
        elif self.question_type == self.QuestionType.TRUE_FALSE:
            if not isinstance(self.correct_answer, bool):
                raise ValidationError(
                    {"correct_answer": "True/false answers must be booleans."}
                )
            if self.answer_options:
                raise ValidationError(
                    {"answer_options": "True/false options are provided by the interface."}
                )
        elif self.question_type == self.QuestionType.SHORT_ANSWER:
            answers = self.correct_answer
            if (
                not isinstance(answers, list)
                or not answers
                or not all(isinstance(item, str) and item.strip() for item in answers)
            ):
                raise ValidationError(
                    {"correct_answer": "Provide one or more accepted text answers."}
                )
            if self.answer_options:
                raise ValidationError(
                    {"answer_options": "Short-answer questions do not use options."}
                )

    def __str__(self):
        return self.prompt[:80]


class Assessment(models.Model):
    activity = models.OneToOneField(
        LearningActivity, related_name="assessment", on_delete=models.CASCADE
    )
    maximum_marks = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("100")
    )
    pass_mark = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0")
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(maximum_marks__gte=0),
                name="assessment_maximum_marks_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(pass_mark__gte=0)
                & Q(pass_mark__lte=models.F("maximum_marks")),
                name="assessment_pass_mark_within_range",
            ),
        ]

    def clean(self):
        if self.activity_id and self.activity.activity_type != LearningActivity.ActivityType.ASSESSMENT:
            raise ValidationError(
                {"activity": "Assessment settings require an assessment activity."}
            )
        if self.pass_mark > self.maximum_marks:
            raise ValidationError(
                {"pass_mark": "The pass mark cannot exceed maximum marks."}
            )


class AssessmentComponent(models.Model):
    assessment = models.ForeignKey(
        Assessment, related_name="components", on_delete=models.CASCADE
    )
    activity = models.ForeignKey(
        LearningActivity, related_name="assessment_components", on_delete=models.PROTECT
    )
    weight_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MaxValueValidator(100)],
    )
    maximum_marks = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0")
    )
    required = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "activity"],
                name="unique_activity_per_assessment",
            ),
            models.UniqueConstraint(
                fields=["assessment", "display_order"],
                name="unique_assessment_component_order",
            ),
            models.CheckConstraint(
                condition=Q(weight_percent__gte=0) & Q(weight_percent__lte=100),
                name="assessment_weight_within_range",
            ),
            models.CheckConstraint(
                condition=Q(maximum_marks__gte=0),
                name="assessment_component_max_marks_nonnegative",
            ),
        ]

    def clean(self):
        if self.activity_id and self.activity.activity_type in {
            LearningActivity.ActivityType.ASSESSMENT,
        }:
            raise ValidationError(
                {"activity": "An assessment cannot contain another assessment."}
            )
        if self.assessment_id:
            total_weight = sum(
                self.assessment.components.exclude(pk=self.pk).values_list(
                    "weight_percent", flat=True
                )
            )
            if total_weight + self.weight_percent > 100:
                raise ValidationError(
                    {"weight_percent": "Component weights cannot total more than 100%."}
                )


class QuizAttempt(models.Model):
    """A learner's stable snapshot of quiz order, result, and elapsed time."""

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In progress"
        SUBMITTED = "submitted", "Submitted"

    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="quiz_attempts", on_delete=models.CASCADE
    )
    quiz = models.ForeignKey(
        QuizConfiguration, related_name="attempts", on_delete=models.CASCADE
    )
    attempt_number = models.PositiveIntegerField()
    question_order = models.JSONField(default=list)
    answer_option_orders = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.IN_PROGRESS
    )
    score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    maximum_marks = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    passed = models.BooleanField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["learner", "quiz", "attempt_number"],
                name="unique_learner_quiz_attempt_number",
            )
        ]


class QuizAnswer(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt, related_name="answers", on_delete=models.CASCADE
    )
    question = models.ForeignKey(
        QuizQuestion, related_name="submitted_answers", on_delete=models.PROTECT
    )
    response = models.JSONField()
    is_correct = models.BooleanField(null=True, blank=True)
    marks_awarded = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"], name="unique_answer_per_attempt_question"
            )
        ]


def validate_submission_file(upload):
    if upload.size > MAX_SUBMISSION_FILE_BYTES:
        raise ValidationError("Each submission file must be 10 MB or smaller.")
    extension = Path(upload.name).suffix.lower()
    if extension not in ALLOWED_SUBMISSION_EXTENSIONS:
        raise ValidationError("This submission file type is not allowed.")

    try:
        if extension == ".pdf":
            if upload.read(5) != b"%PDF-":
                raise ValidationError("The uploaded file is not a valid PDF.")
        elif extension == ".zip":
            if not zipfile.is_zipfile(upload):
                raise ValidationError("The uploaded file is not a valid ZIP archive.")
        elif extension in {".png", ".jpg", ".jpeg"}:
            with Image.open(upload) as image:
                expected_format = "PNG" if extension == ".png" else "JPEG"
                if image.format != expected_format:
                    raise ValidationError(
                        "The uploaded image content does not match its extension."
                    )
                image.verify()
        else:
            upload.read().decode("utf-8")
    except (
        UnicodeDecodeError,
        UnidentifiedImageError,
        Image.DecompressionBombError,
        OSError,
        zipfile.BadZipFile,
    ) as error:
        raise ValidationError(
            "The uploaded file content does not match its supported type."
        ) from error
    finally:
        upload.seek(0)


class ActivitySubmission(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        GRADED = "graded", "Graded"
        RETURNED = "returned", "Returned for revision"

    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="activity_submissions",
        on_delete=models.CASCADE,
    )
    activity = models.ForeignKey(
        LearningActivity, related_name="submissions", on_delete=models.CASCADE
    )
    attempt_number = models.PositiveIntegerField()
    submission_text = models.TextField(blank=True)
    repository_url = models.URLField(blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    submitted_at = models.DateTimeField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="graded_activity_submissions",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    graded_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attempt_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["learner", "activity", "attempt_number"],
                name="unique_learner_activity_submission_attempt",
            )
        ]


class SubmissionFile(models.Model):
    submission = models.ForeignKey(
        ActivitySubmission, related_name="files", on_delete=models.CASCADE
    )
    file = models.FileField(
        upload_to=submission_file_upload_path,
        storage=PrivateSubmissionStorage(),
        validators=[
            FileExtensionValidator(
                allowed_extensions=[
                    "pdf", "txt", "md", "zip", "html", "css", "js",
                    "py", "png", "jpg", "jpeg",
                ]
            ),
            validate_submission_file,
        ],
    )
    original_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)


class ProgressRecord(models.Model):
    """Per-user state for canonical items and their derived containers."""

    class Status(models.TextChoices):
        NOT_STARTED = "not_started", "Not started"
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"

    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="learning_progress", on_delete=models.CASCADE
    )
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    target = GenericForeignKey("content_type", "object_id")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NOT_STARTED
    )
    completion_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0"),
        validators=[MaxValueValidator(100)],
    )
    attempts = models.PositiveIntegerField(default=0)
    score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    maximum_score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["learner", "content_type", "object_id"],
                name="unique_progress_per_learner_content",
            ),
            models.CheckConstraint(
                condition=Q(completion_percent__gte=0)
                & Q(completion_percent__lte=100),
                name="progress_percent_within_range",
            ),
        ]
        indexes = [
            models.Index(fields=["learner", "status"]),
            models.Index(fields=["content_type", "object_id"]),
        ]

    def clean(self):
        allowed_models = {
            Course,
            CourseSection,
            CourseTopic,
            Lesson,
            LearningPathway,
            AcademicProgramme,
            ProgrammeNode,
            LearningActivity,
        }
        if self.content_type_id and self.content_type.model_class() not in allowed_models:
            raise ValidationError({"content_type": "This content cannot have progress."})
