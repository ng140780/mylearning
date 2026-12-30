from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class PromptTemplate(models.Model):
    """Reusable staff-owned prompt metadata; instruction text is not secret."""

    name = models.CharField(max_length=180)
    key = models.SlugField(max_length=180, unique=True)
    purpose = models.CharField(max_length=40)
    system_prompt = models.TextField()
    user_prompt_template = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def clean(self):
        if not self.name.strip():
            raise ValidationError({"name": "Prompt name is required."})
        if not self.user_prompt_template.strip():
            raise ValidationError(
                {"user_prompt_template": "User prompt template is required."}
            )


class AIGenerationRequest(models.Model):
    class Purpose(models.TextChoices):
        COURSE_OUTLINE = "course_outline", "Course outline"
        LESSON = "lesson", "Lesson"
        QUIZ = "quiz", "Quiz"
        ASSIGNMENT = "assignment", "Assignment"
        PROJECT = "project", "Project"
        STUDY_GUIDE = "study_guide", "Study guide"
        RESOURCE = "resource", "Resource suggestions"
        ASSISTANT = "assistant", "Learning assistant"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        GENERATED = "generated", "Generated"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        FAILED = "failed", "Failed"

    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="ai_generation_requests",
        on_delete=models.CASCADE,
    )
    purpose = models.CharField(max_length=40, choices=Purpose.choices)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    instructions = models.TextField(blank=True)
    context = models.JSONField(default=dict, blank=True)
    provider_name = models.CharField(max_length=80)
    model_name = models.CharField(max_length=120, blank=True)
    provider_metadata = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["requester", "status"]),
            models.Index(fields=["purpose", "status"]),
        ]


class AIGeneratedDraft(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        IMPORTED = "imported", "Imported"

    request = models.ForeignKey(
        AIGenerationRequest,
        related_name="drafts",
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=180)
    content = models.JSONField(default=dict)
    edited_content = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    validation_issues = models.JSONField(default=list, blank=True)
    import_target = models.CharField(max_length=40, blank=True)
    import_id = models.PositiveBigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["status", "request"]),
        ]


class AIConversation(models.Model):
    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="ai_conversations",
        on_delete=models.CASCADE,
    )
    lesson = models.ForeignKey(
        "courses.Lesson",
        null=True,
        blank=True,
        related_name="ai_conversations",
        on_delete=models.SET_NULL,
    )
    title = models.CharField(max_length=180, blank=True)
    provider_name = models.CharField(max_length=80, blank=True)
    model_name = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [models.Index(fields=["learner", "-updated_at"])]


class AIConversationMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"

    conversation = models.ForeignKey(
        AIConversation,
        related_name="messages",
        on_delete=models.CASCADE,
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    content = models.TextField()
    grounding = models.JSONField(default=dict, blank=True)
    provider_metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
