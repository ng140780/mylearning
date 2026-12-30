from django.db import transaction
from django.db.models import Count
from django.utils.text import slugify
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.filters import OrderingFilter, SearchFilter
from django.contrib.contenttypes.models import ContentType
from django.db.models import F, Max, Prefetch, Q

from config.permissions import PublicReadStaffWrite
from .models import Course, CourseSection, CourseTopic, LearningResource, Lesson
from .serializers import (
    CourseDetailSerializer,
    CourseListSerializer,
    CourseSectionSerializer,
    CourseTopicSerializer,
    LearningResourceSerializer,
    LessonSerializer,
    CourseWriteSerializer,
    CourseSectionWriteSerializer,
    CourseTopicWriteSerializer,
    LessonWriteSerializer,
    LearningResourceWriteSerializer,
)


def validate_course(course):
    """Return beginner-friendly publishing issues without mutating course data."""
    issues = []
    if not course.title.strip():
        issues.append("Course title is required.")
    if not course.description.strip():
        issues.append("Course description is required.")
    if not course.short_description.strip():
        issues.append("Short description is required.")
    if course.estimated_duration <= 0:
        issues.append("Estimated duration must be greater than zero.")
    if not course.learning_objectives:
        issues.append("Add at least one learning objective.")
    if not course.sections.exists():
        issues.append("Add at least one course section.")
    for section in course.sections.prefetch_related("topics__lessons"):
        if not section.topics.exists():
            issues.append(f"Section '{section.title}' has no topics.")
        for topic in section.topics.all():
            if not topic.lessons.exists():
                issues.append(
                    f"Topic '{topic.title}' in '{section.title}' has no lessons."
                )
            for lesson in topic.lessons.all():
                if not lesson.title.strip():
                    issues.append(f"Lesson in topic '{topic.title}' needs a title.")
    return issues


class CourseViewSet(viewsets.ModelViewSet):
    """Read-only catalogue and detail API for canonical course content."""

    permission_classes = [PublicReadStaffWrite]
    lookup_field = "slug"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "short_description", "description"]
    ordering_fields = ["title", "estimated_duration", "created_at"]

    def get_queryset(self):
        lessons = Lesson.objects.prefetch_related(
            "activity_placements__activity__assessment",
            "learning_resources",
        )
        queryset = Course.objects.all().prefetch_related(
            "learning_resources",
            Prefetch(
                "sections__topics__lessons",
                queryset=lessons,
            ),
            "activity_placements__activity__assessment",
        )
        difficulty = self.request.query_params.get("difficulty")
        publication_status = self.request.query_params.get("publication_status")
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                publication_status=Course.PublicationStatus.PUBLISHED
            )
        elif publication_status:
            queryset = queryset.filter(publication_status=publication_status)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CourseDetailSerializer
        if self.action in {"create", "update", "partial_update"}:
            return CourseWriteSerializer
        return CourseListSerializer

    def destroy(self, request, *args, **kwargs):
        course = self.get_object()
        pathway_refs = course.pathway_links.count()
        programme_refs = course.programme_links.count()
        activity_refs = course.activity_placements.count()
        if pathway_refs or programme_refs or activity_refs:
            return Response(
                {
                    "detail": "This course is reused elsewhere.",
                    "pathway_references": pathway_refs,
                    "programme_references": programme_refs,
                    "activity_references": activity_refs,
                },
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def publish(self, request, slug=None):
        course = self.get_object()
        issues = validate_course(course)
        if issues:
            return Response(
                {"detail": "Resolve validation issues before publishing.", "issues": issues},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course.publication_status = Course.PublicationStatus.PUBLISHED
        course.save(update_fields=["publication_status", "updated_at"])
        return Response(CourseDetailSerializer(course, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, slug=None):
        course = self.get_object()
        course.publication_status = Course.PublicationStatus.ARCHIVED
        course.save(update_fields=["publication_status", "updated_at"])
        return Response(CourseDetailSerializer(course, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["get"])
    def validate_content(self, request, slug=None):
        course = self.get_object()
        issues = validate_course(course)
        return Response({"valid": not issues, "issues": issues})

    @action(detail=True, methods=["get"])
    def references(self, request, slug=None):
        course = self.get_object()
        return Response(
            {
                "pathways": [
                    {"id": link.id, "title": link.pathway.title, "slug": link.pathway.slug}
                    for link in course.pathway_links.select_related("pathway")
                ],
                "programme_nodes": [
                    {
                        "id": link.id,
                        "title": link.node.title,
                        "programme": link.node.programme.title,
                    }
                    for link in course.programme_links.select_related("node__programme")
                ],
                "activities": [
                    {
                        "id": placement.id,
                        "title": placement.activity.title,
                        "slug": placement.activity.slug,
                    }
                    for placement in course.activity_placements.select_related("activity")
                ],
            }
        )

    @action(detail=True, methods=["post"])
    def duplicate(self, request, slug=None):
        source = self.get_object()
        base_slug = f"{source.slug}-copy"
        duplicate_slug = base_slug
        counter = 2
        while Course.objects.filter(slug=duplicate_slug).exists():
            duplicate_slug = f"{base_slug}-{counter}"
            counter += 1
        with transaction.atomic():
            duplicate_course = Course.objects.create(
                title=f"{source.title} (Copy)",
                slug=duplicate_slug,
                description=source.description,
                short_description=source.short_description,
                thumbnail=source.thumbnail.name if source.thumbnail else "",
                difficulty=source.difficulty,
                learning_objectives=source.learning_objectives,
                estimated_duration=source.estimated_duration,
                publication_status=Course.PublicationStatus.DRAFT,
            )
            for source_section in source.sections.all():
                duplicate_section = CourseSection.objects.create(
                    course=duplicate_course,
                    title=source_section.title,
                    description=source_section.description,
                    display_order=source_section.display_order,
                )
                for source_topic in source_section.topics.all():
                    duplicate_topic = CourseTopic.objects.create(
                        section=duplicate_section,
                        title=source_topic.title,
                        description=source_topic.description,
                        display_order=source_topic.display_order,
                    )
                    for source_lesson in source_topic.lessons.all():
                        Lesson.objects.create(
                            topic=duplicate_topic,
                            title=source_lesson.title,
                            slug=source_lesson.slug,
                            description=source_lesson.description,
                            lesson_type=source_lesson.lesson_type,
                            content=source_lesson.content,
                            video_url=source_lesson.video_url,
                            duration=source_lesson.duration,
                            display_order=source_lesson.display_order,
                            publication_status=Lesson.PublicationStatus.DRAFT,
                        )
        return Response(
            CourseDetailSerializer(
                duplicate_course, context=self.get_serializer_context()
            ).data,
            status=status.HTTP_201_CREATED,
        )


class CourseSectionViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = CourseSectionSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]
    serializer_class = CourseSectionWriteSerializer

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        previous = CourseSection.objects.filter(course=course).aggregate(
            order=Max("display_order")
        )["order"]
        serializer.save(
            display_order=(previous if previous is not None else 0) + 1
            if previous is not None
            else 0
        )

    def destroy(self, request, *args, **kwargs):
        section = self.get_object()
        progress_count = section.topics.filter(
            lessons__learning_progress__isnull=False
        ).count()
        if progress_count:
            return Response(
                {
                    "detail": "This section contains lessons with learner progress.",
                    "progress_records": progress_count,
                },
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)

    def get_queryset(self):
        lessons = Lesson.objects.prefetch_related(
            "activity_placements__activity__assessment",
            "learning_resources",
        )
        queryset = CourseSection.objects.select_related("course").prefetch_related(
            Prefetch("topics__lessons", queryset=lessons),
            "learning_resources",
        )
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                course__publication_status=Course.PublicationStatus.PUBLISHED
            )
        return queryset

    @action(detail=False, methods=["post"], url_path="reorder")
    def reorder(self, request):
        course_id = request.data.get("course")
        ordered_ids = request.data.get("ordered_ids")
        if not isinstance(course_id, int) or not isinstance(ordered_ids, list):
            raise ValidationError(
                {"detail": "Provide course and ordered_ids."}
            )
        sections = CourseSection.objects.filter(course_id=course_id)
        if len(set(ordered_ids)) != len(ordered_ids) or set(
            ordered_ids
        ) != set(sections.values_list("pk", flat=True)):
            raise ValidationError(
                {"ordered_ids": "Provide every section exactly once."}
            )
        with transaction.atomic():
            offset = len(ordered_ids) + max(
                sections.values_list("display_order", flat=True), default=0
            ) + 1
            sections.update(display_order=F("display_order") + offset)
            for position, section_id in enumerate(ordered_ids):
                sections.filter(pk=section_id).update(display_order=position)
        return Response(
            CourseSectionWriteSerializer(
                sections.order_by("display_order", "id"),
                many=True,
                context=self.get_serializer_context(),
            ).data
        )


class CourseTopicViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = CourseTopicSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]
    serializer_class = CourseTopicWriteSerializer

    def perform_create(self, serializer):
        section = serializer.validated_data["section"]
        previous = CourseTopic.objects.filter(section=section).aggregate(
            order=Max("display_order")
        )["order"]
        serializer.save(
            display_order=(previous if previous is not None else 0) + 1
            if previous is not None
            else 0
        )

    def destroy(self, request, *args, **kwargs):
        topic = self.get_object()
        if topic.lessons.filter(learning_progress__isnull=False).exists():
            return Response(
                {
                    "detail": "This topic contains lessons with learner progress.",
                },
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)

    def get_queryset(self):
        queryset = CourseTopic.objects.select_related(
            "section__course"
        ).prefetch_related(
            Prefetch(
                "lessons",
                queryset=Lesson.objects.prefetch_related(
                    "activity_placements__activity__assessment",
                    "learning_resources",
                ),
            ),
            "learning_resources",
        )
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                section__course__publication_status=Course.PublicationStatus.PUBLISHED
            )
        return queryset

    @action(detail=True, methods=["post"], url_path="move")
    def move(self, request, pk=None):
        topic = self.get_object()
        section_id = request.data.get("section")
        section = CourseSection.objects.filter(pk=section_id).first()
        if section is None:
            raise ValidationError({"section": "The destination section is invalid."})
        previous = CourseTopic.objects.filter(section=section).aggregate(
            order=Max("display_order")
        )["order"]
        topic.section = section
        topic.display_order = (previous if previous is not None else -1) + 1
        topic.save(update_fields=["section", "display_order"])
        return Response(CourseTopicWriteSerializer(topic).data)

    @action(detail=False, methods=["post"], url_path="reorder")
    def reorder(self, request):
        section_id = request.data.get("section")
        ordered_ids = request.data.get("ordered_ids")
        topics = CourseTopic.objects.filter(section_id=section_id)
        if len(set(ordered_ids or [])) != len(ordered_ids or []) or set(
            ordered_ids or []
        ) != set(topics.values_list("pk", flat=True)):
            raise ValidationError(
                {"ordered_ids": "Provide every topic exactly once."}
            )
        with transaction.atomic():
            offset = len(ordered_ids) + max(
                topics.values_list("display_order", flat=True), default=0
            ) + 1
            topics.update(display_order=F("display_order") + offset)
            for position, topic_id in enumerate(ordered_ids):
                topics.filter(pk=topic_id).update(display_order=position)
        return Response(
            CourseTopicWriteSerializer(
                topics.order_by("display_order", "id"),
                many=True,
                context=self.get_serializer_context(),
            ).data
        )


class LessonViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = LessonSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["display_order", "duration", "title"]

    def get_serializer_class(self):
        if self.action in {"create", "update", "partial_update"}:
            return LessonWriteSerializer
        if self.action in {"retrieve", "list"}:
            return LessonSerializer
        return LessonWriteSerializer

    def perform_create(self, serializer):
        topic = serializer.validated_data["topic"]
        previous = Lesson.objects.filter(topic=topic).aggregate(
            order=Max("display_order")
        )["order"]
        serializer.save(
            display_order=(
                (previous if previous is not None else 0) + 1
            )
        )

    def destroy(self, request, *args, **kwargs):
        lesson = self.get_object()
        if lesson.learning_progress.exists():
            return Response(
                {
                    "detail": "This lesson has learner progress.",
                    "progress_records": lesson.learning_progress.count(),
                },
                status=status.HTTP_409_CONFLICT,
            )
        if lesson.activity_placements.exists():
            return Response(
                {
                    "detail": "This lesson has reusable learning activities.",
                    "activity_references": lesson.activity_placements.count(),
                },
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)

    def get_queryset(self):
        queryset = Lesson.objects.select_related(
            "topic__section__course"
        ).prefetch_related(
            "activity_placements__activity__assessment",
            "learning_resources",
        )
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                publication_status=Lesson.PublicationStatus.PUBLISHED,
                topic__section__course__publication_status=Course.PublicationStatus.PUBLISHED,
            )
        return queryset

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        lesson = self.get_object()
        if not lesson.title.strip():
            return Response(
                {"detail": "Lesson title is required.", "issues": ["Lesson title is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        lesson.publication_status = Lesson.PublicationStatus.PUBLISHED
        lesson.save(update_fields=["publication_status", "updated_at"])
        return Response(LessonWriteSerializer(lesson).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        lesson = self.get_object()
        lesson.publication_status = Lesson.PublicationStatus.ARCHIVED
        lesson.save(update_fields=["publication_status", "updated_at"])
        return Response(LessonWriteSerializer(lesson).data)

    @action(detail=True, methods=["post"], url_path="move")
    def move(self, request, pk=None):
        lesson = self.get_object()
        topic_id = request.data.get("topic")
        topic = CourseTopic.objects.filter(pk=topic_id).first()
        if topic is None:
            raise ValidationError({"topic": "The destination topic is invalid."})
        previous = Lesson.objects.filter(topic=topic).aggregate(
            order=Max("display_order")
        )["order"]
        lesson.topic = topic
        lesson.display_order = (previous if previous is not None else -1) + 1
        lesson.save(update_fields=["topic", "display_order"])
        return Response(LessonWriteSerializer(lesson).data)

    @action(detail=False, methods=["post"], url_path="reorder")
    def reorder(self, request):
        topic_id = request.data.get("topic")
        ordered_ids = request.data.get("ordered_ids")
        lessons = Lesson.objects.filter(topic_id=topic_id)
        if len(set(ordered_ids or [])) != len(ordered_ids or []) or set(
            ordered_ids or []
        ) != set(lessons.values_list("pk", flat=True)):
            raise ValidationError(
                {"ordered_ids": "Provide every lesson exactly once."}
            )
        with transaction.atomic():
            offset = len(ordered_ids) + max(
                lessons.values_list("display_order", flat=True), default=0
            ) + 1
            lessons.update(display_order=F("display_order") + offset)
            for position, lesson_id in enumerate(ordered_ids):
                lessons.filter(pk=lesson_id).update(display_order=position)
        return Response(
            LessonWriteSerializer(
                lessons.order_by("display_order", "id"),
                many=True,
                context=self.get_serializer_context(),
            ).data
        )


class LearningResourceViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = LearningResourceSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["title", "created_at"]
    serializer_class = LearningResourceWriteSerializer

    def get_queryset(self):
        queryset = LearningResource.objects.select_related("content_type")
        category = self.request.query_params.get("category")
        tag = self.request.query_params.get("tag")
        if category:
            queryset = queryset.filter(category__iexact=category)
        if tag:
            queryset = queryset.filter(tags__icontains=tag)
        if self.request.user.is_staff:
            return queryset

        published_courses = Course.objects.filter(
            publication_status=Course.PublicationStatus.PUBLISHED
        ).values("pk")
        visible_lessons = Lesson.objects.filter(
            publication_status=Lesson.PublicationStatus.PUBLISHED,
            topic__section__course__publication_status=Course.PublicationStatus.PUBLISHED,
        ).values("pk")
        content_types = {
            model: ContentType.objects.get_for_model(model)
            for model in (Course, CourseSection, CourseTopic, Lesson)
        }
        return queryset.filter(
            Q(content_type=content_types[Course], object_id__in=published_courses)
            | Q(
                content_type=content_types[CourseSection],
                object_id__in=CourseSection.objects.filter(
                    course__publication_status=Course.PublicationStatus.PUBLISHED
                ).values("pk"),
            )
            | Q(
                content_type=content_types[CourseTopic],
                object_id__in=CourseTopic.objects.filter(
                    section__course__publication_status=Course.PublicationStatus.PUBLISHED
                ).values("pk"),
            )
            | Q(content_type=content_types[Lesson], object_id__in=visible_lessons)
        )
