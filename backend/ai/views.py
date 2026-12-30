import json
from decimal import Decimal

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.utils.text import slugify
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from activities.models import (
    LearningActivity,
    QuizConfiguration,
    QuizQuestion,
)
from courses.models import Course, CourseSection, CourseTopic, LearningResource, Lesson
from pathways.models import LearningPathway
from programmes.models import AcademicProgramme
from .models import (
    AIConversation,
    AIConversationMessage,
    AIGeneratedDraft,
    AIGenerationRequest,
    PromptTemplate,
)
from .providers import AIProviderError, get_ai_adapter
from .serializers import (
    AIConversationSerializer,
    AIGeneratedDraftSerializer,
    AIGenerationRequestSerializer,
    PromptTemplateSerializer,
)


def build_context(context):
    """Collect read-only LMS context for a provider prompt."""
    parts = []
    course = Course.objects.filter(pk=context.get("course_id")).first()
    if course:
        parts.append({
            "course": course.title,
            "description": course.description,
            "objectives": course.learning_objectives,
            "sections": [
                {
                    "title": section.title,
                    "topics": [
                        {
                            "title": topic.title,
                            "lessons": [lesson.title for lesson in topic.lessons.all()],
                        }
                        for topic in section.topics.all()
                    ],
                }
                for section in course.sections.prefetch_related("topics__lessons")
            ],
        })
    lesson = Lesson.objects.select_related(
        "topic__section__course"
    ).filter(pk=context.get("lesson_id")).first()
    if lesson:
        parts.append({
            "lesson": lesson.title,
            "description": lesson.description,
            "content": lesson.content,
            "course": lesson.topic.section.course.title,
        })
    pathway = LearningPathway.objects.filter(pk=context.get("pathway_id")).first()
    if pathway:
        parts.append({
            "pathway": pathway.title,
            "description": pathway.description,
            "objectives": pathway.learning_objectives,
        })
    programme = AcademicProgramme.objects.filter(pk=context.get("programme_id")).first()
    if programme:
        parts.append({
            "programme": programme.title,
            "qualification_type": programme.qualification_type,
            "objectives": programme.learning_objectives,
        })
    return parts


class PromptTemplateViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = PromptTemplateSerializer
    queryset = PromptTemplate.objects.all()
    search_fields = ["name", "key", "purpose"]


class AIGenerationRequestViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = AIGenerationRequestSerializer

    def get_queryset(self):
        return AIGenerationRequest.objects.filter(requester=self.request.user)

    @action(detail=False, methods=["post"], url_path="generate")
    def generate(self, request):
        serializer = AIGenerationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        generation = AIGenerationRequest.objects.create(
            requester=request.user,
            purpose=serializer.validated_data["purpose"],
            instructions=serializer.validated_data.get("instructions", ""),
            context=serializer.validated_data.get("context", {}),
            provider_name=settings.AI_PROVIDER,
            model_name=settings.AI_MODEL,
        )
        template = PromptTemplate.objects.filter(
            purpose=generation.purpose,
            is_active=True,
        ).first()
        system_prompt = template.system_prompt if template else (
            "You are an educational content assistant. Return valid JSON only."
        )
        user_template = template.user_prompt_template if template else (
            "Create draft educational content for the requested purpose."
        )
        prompt = (
            f"{system_prompt}\n\n{user_template}\n\n"
            f"Purpose: {generation.purpose}\n"
            f"Instructions: {generation.instructions}\n"
            f"LMS context JSON:\n{json.dumps(build_context(generation.context), ensure_ascii=False)}"
        )
        try:
            response = get_ai_adapter().generate(
                prompt,
                {"purpose": generation.purpose},
            )
            if not isinstance(response, dict):
                raise AIProviderError("The provider response must be a JSON object.")
            title = str(response.get("title") or f"Generated {generation.purpose.replace('_', ' ')}").strip()
            if not title:
                raise AIProviderError("The provider returned no draft title.")
            draft = AIGeneratedDraft.objects.create(
                request=generation,
                title=title[:180],
                content=response,
                edited_content=response,
            )
            generation.status = AIGenerationRequest.Status.GENERATED
            generation.provider_metadata = {
                "adapter": generation.provider_name,
                "model": generation.model_name,
                "context_keys": list(generation.context.keys()),
            }
            generation.save(update_fields=["status", "provider_metadata", "updated_at"])
            return Response(
                AIGenerationRequestSerializer(generation).data,
                status=status.HTTP_201_CREATED,
            )
        except AIProviderError as exception:
            generation.status = AIGenerationRequest.Status.FAILED
            generation.error_message = str(exception)
            generation.save(update_fields=["status", "error_message", "updated_at"])
            return Response(
                {
                    "detail": "AI generation is unavailable.",
                    "error": str(exception),
                    "request_id": generation.id,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class AIGeneratedDraftViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = AIGeneratedDraftSerializer

    def get_queryset(self):
        return AIGeneratedDraft.objects.filter(request__requester=self.request.user)

    def validate_draft(self, draft):
        content = draft.edited_content or draft.content
        issues = []
        if not draft.title.strip():
            issues.append("Draft title is required.")
        if not isinstance(content, dict) or not content:
            issues.append("Draft content must be a non-empty object.")
        return issues

    @action(detail=True, methods=["post"])
    def preview(self, request, pk=None):
        draft = self.get_object()
        issues = self.validate_draft(draft)
        draft.validation_issues = issues
        draft.save(update_fields=["validation_issues", "updated_at"])
        return Response({
            "draft": AIGeneratedDraftSerializer(draft).data,
            "valid": not issues,
            "issues": issues,
        })

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        draft = self.get_object()
        issues = self.validate_draft(draft)
        if issues:
            draft.validation_issues = issues
            draft.save(update_fields=["validation_issues", "updated_at"])
            return Response(
                {"detail": "Draft is incomplete.", "issues": issues},
                status=status.HTTP_400_BAD_REQUEST,
            )
        draft.status = AIGeneratedDraft.Status.APPROVED
        draft.request.status = AIGenerationRequest.Status.APPROVED
        draft.save(update_fields=["status", "updated_at"])
        draft.request.save(update_fields=["status", "updated_at"])
        return Response(AIGeneratedDraftSerializer(draft).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        draft = self.get_object()
        draft.status = AIGeneratedDraft.Status.REJECTED
        draft.request.status = AIGenerationRequest.Status.REJECTED
        draft.save(update_fields=["status", "updated_at"])
        draft.request.save(update_fields=["status", "updated_at"])
        return Response(AIGeneratedDraftSerializer(draft).data)

    @action(detail=True, methods=["post"])
    def import_content(self, request, pk=None):
        draft = self.get_object()
        if draft.status not in {
            AIGeneratedDraft.Status.APPROVED,
            AIGeneratedDraft.Status.IMPORTED,
        }:
            return Response(
                {"detail": "Only approved drafts can be imported."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target_type = request.data.get("target_type")
        target_id = request.data.get("target_id")
        content = draft.edited_content or draft.content
        with transaction.atomic():
            if target_type == "course":
                existing = Course.objects.filter(title=draft.title).first()
                if existing:
                    draft.import_target = "course"
                    draft.import_id = existing.id
                else:
                    base_slug = slugify(draft.title) or f"ai-course-{draft.id}"
                    unique_slug = base_slug
                    counter = 2
                    while Course.objects.filter(slug=unique_slug).exists():
                        unique_slug = f"{base_slug}-{counter}"
                        counter += 1
                    course = Course.objects.create(
                        title=draft.title,
                        slug=unique_slug,
                        description=str(content.get("description", "")),
                        short_description=str(content.get("short_description", "")),
                        learning_objectives=(
                            content.get("objectives", [])
                            if isinstance(content.get("objectives", []), list)
                            else []
                        ),
                        estimated_duration=int(content.get("estimated_duration", 30)),
                        publication_status=Course.PublicationStatus.DRAFT,
                    )
                    for section_index, section_data in enumerate(content.get("sections", [])):
                        if not isinstance(section_data, dict):
                            continue
                        section = CourseSection.objects.create(
                            course=course,
                            title=str(section_data.get("title", f"Section {section_index + 1}")),
                            description=str(section_data.get("description", "")),
                            display_order=section_index,
                        )
                        for topic_index, topic_data in enumerate(section_data.get("topics", [])):
                            if not isinstance(topic_data, dict):
                                continue
                            topic = CourseTopic.objects.create(
                                section=section,
                                title=str(topic_data.get("title", f"Topic {topic_index + 1}")),
                                description=str(topic_data.get("description", "")),
                                display_order=topic_index,
                            )
                            for lesson_index, lesson_data in enumerate(topic_data.get("lessons", [])):
                                if isinstance(lesson_data, str):
                                    lesson_data = {"title": lesson_data}
                                if not isinstance(lesson_data, dict):
                                    continue
                                title = str(lesson_data.get("title", f"Lesson {lesson_index + 1}"))
                                Lesson.objects.create(
                                    topic=topic,
                                    title=title,
                                    slug=slugify(title) or f"lesson-{lesson_index + 1}",
                                    description=str(lesson_data.get("description", "")),
                                    lesson_type=Lesson.LessonType.TEXT,
                                    content=lesson_data.get("content", []),
                                    publication_status=Lesson.PublicationStatus.DRAFT,
                                    display_order=lesson_index,
                                )
                    draft.import_target = "course"
                    draft.import_id = course.id
            elif target_type == "lesson":
                course = Course.objects.filter(pk=target_id).first()
                if course is None:
                    return Response(
                        {"detail": "The target course does not exist."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                section = course.sections.first() or CourseSection.objects.create(
                    course=course,
                    title="AI Generated Content",
                    display_order=course.sections.count(),
                )
                topic = section.topics.first() or CourseTopic.objects.create(
                    section=section,
                    title=draft.title,
                    display_order=section.topics.count(),
                )
                lesson = Lesson.objects.create(
                    topic=topic,
                    title=draft.title,
                    slug=slugify(draft.title) or f"ai-draft-{draft.id}",
                    description=str(content.get("description", "")),
                    lesson_type=Lesson.LessonType.TEXT,
                    content=content.get("content", []) if isinstance(content.get("content", []), list) else [],
                    publication_status=Lesson.PublicationStatus.DRAFT,
                )
                draft.import_target = "lesson"
                draft.import_id = lesson.id
            elif target_type == "activity":
                activity_type = str(content.get("activity_type", "assignment"))
                if activity_type not in {"quiz", "assignment", "project", "assessment"}:
                    activity_type = "assignment"
                activity = LearningActivity.objects.create(
                    title=draft.title,
                    slug=slugify(draft.title) or f"ai-draft-{draft.id}",
                    description=str(content.get("description", "")),
                    instructions=str(content.get("instructions", "")),
                    activity_type=activity_type,
                    publication_status=LearningActivity.PublicationStatus.DRAFT,
                    maximum_marks=Decimal(str(content.get("maximum_marks", 100))),
                )
                if activity_type == "quiz":
                    quiz = QuizConfiguration.objects.create(
                        activity=activity,
                        pass_mark=Decimal(str(content.get("pass_mark", 0))),
                    )
                    for index, question in enumerate(content.get("questions", [])):
                        if not isinstance(question, dict):
                            continue
                        QuizQuestion.objects.create(
                            quiz=quiz,
                            prompt=str(question.get("prompt", "")),
                            question_type=str(question.get("question_type", "short_answer")),
                            answer_options=question.get("answer_options", []),
                            correct_answer=question.get("correct_answer", ""),
                            explanation=str(question.get("explanation", "")),
                            marks=Decimal(str(question.get("marks", 1))),
                            display_order=index,
                        )
                draft.import_target = "activity"
                draft.import_id = activity.id
            elif target_type == "resource":
                resource = LearningResource.objects.create(
                    title=draft.title,
                    description=str(content.get("description", "")),
                    resource_type=LearningResource.ResourceType.LINK,
                    external_url=str(content.get("external_url", "") or "https://example.com"),
                    category=str(content.get("category", "AI generated")),
                    tags=content.get("tags", []) if isinstance(content.get("tags", []), list) else [],
                )
                if target_id:
                    course = Course.objects.filter(pk=target_id).first()
                    if course:
                        resource.content_type = ContentType.objects.get_for_model(Course)
                        resource.object_id = course.id
                        resource.save(update_fields=["content_type", "object_id"])
                draft.import_target = "resource"
                draft.import_id = resource.id
            else:
                return Response(
                    {"detail": "Choose a valid import target."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            draft.status = AIGeneratedDraft.Status.IMPORTED
            draft.save(update_fields=["status", "import_target", "import_id", "updated_at"])
        return Response(AIGeneratedDraftSerializer(draft).data)


class AIProviderStatusView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response({
            "provider": settings.AI_PROVIDER,
            "model": settings.AI_MODEL or None,
            "api_base_configured": bool(settings.AI_API_BASE_URL),
            "api_key_configured": bool(settings.AI_API_KEY),
            "timeout_seconds": settings.AI_REQUEST_TIMEOUT_SECONDS,
        })


class AIConversationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = AIConversationSerializer

    def get_queryset(self):
        return AIConversation.objects.filter(
            learner=self.request.user
        ).prefetch_related("messages")

    def perform_create(self, serializer):
        serializer.save(
            learner=self.request.user,
            provider_name=settings.AI_PROVIDER,
            model_name=settings.AI_MODEL,
        )

    @action(detail=True, methods=["post"])
    def message(self, request, pk=None):
        conversation = self.get_object()
        user_content = str(request.data.get("message", "")).strip()
        if not user_content:
            return Response(
                {"detail": "A message is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        lesson = conversation.lesson
        grounding = {
            "grounded": bool(lesson),
            "source": (
                "course material"
                if lesson
                else "general AI knowledge"
            ),
        }
        if lesson:
            grounding.update({
                "lesson_id": lesson.id,
                "lesson_title": lesson.title,
                "course_title": lesson.topic.section.course.title,
            })
        AIConversationMessage.objects.create(
            conversation=conversation,
            role=AIConversationMessage.Role.USER,
            content=user_content,
        )
        context = {"lesson_id": lesson.id} if lesson else {}
        if lesson:
            context["course_id"] = lesson.topic.section.course.id
        prompt = (
            "Clearly distinguish answers grounded in course material from general knowledge.\n"
            f"Course context: {json.dumps(build_context(context), ensure_ascii=False)}\n"
            f"Learner question: {user_content}"
        )
        try:
            provider_response = get_ai_adapter().generate(
                prompt,
                {"purpose": "assistant", "lesson_id": getattr(lesson, "id", None)},
            )
            if isinstance(provider_response, dict):
                answer = str(
                    provider_response.get("answer")
                    or provider_response.get("content")
                    or json.dumps(provider_response)
                )
            else:
                answer = str(provider_response)
            provider_metadata = {
                "adapter": conversation.provider_name,
                "model": conversation.model_name,
            }
            assistant_available = True
        except AIProviderError as exception:
            answer = (
                "The AI assistant is unavailable. No answer was generated from "
                "course or general knowledge."
            )
            provider_metadata = {"error": str(exception)}
            assistant_available = False
        message = AIConversationMessage.objects.create(
            conversation=conversation,
            role=AIConversationMessage.Role.ASSISTANT,
            content=answer,
            grounding=grounding,
            provider_metadata=provider_metadata if assistant_available else {},
        )
        return Response({
            "message": {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "grounding": message.grounding,
                "provider_metadata": provider_metadata if assistant_available else {},
            },
            "assistant_available": assistant_available,
        })
