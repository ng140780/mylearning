from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from django.contrib.contenttypes.models import ContentType
from django.db.models import Prefetch, Q

from config.permissions import PublicReadStaffWrite
from .models import Course, CourseSection, CourseTopic, LearningResource, Lesson
from .serializers import (
    CourseDetailSerializer,
    CourseListSerializer,
    CourseSectionSerializer,
    CourseTopicSerializer,
    LearningResourceSerializer,
    LessonSerializer,
)


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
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
        return CourseListSerializer


class CourseSectionViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = CourseSectionSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]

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


class CourseTopicViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = CourseTopicSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]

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


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = LessonSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["display_order", "duration", "title"]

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


class LearningResourceViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = LearningResourceSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["title", "created_at"]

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
