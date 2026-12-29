from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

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

    lookup_field = "slug"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "short_description", "description"]
    ordering_fields = ["title", "estimated_duration", "created_at"]

    def get_queryset(self):
        queryset = Course.objects.all().prefetch_related(
            "sections__topics__lessons"
        )
        difficulty = self.request.query_params.get("difficulty")
        publication_status = self.request.query_params.get("publication_status")
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        if publication_status:
            queryset = queryset.filter(publication_status=publication_status)
        else:
            queryset = queryset.filter(
                publication_status=Course.PublicationStatus.PUBLISHED
            )
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CourseDetailSerializer
        return CourseListSerializer


class CourseSectionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CourseSection.objects.select_related("course").prefetch_related(
        "topics__lessons"
    )
    serializer_class = CourseSectionSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]


class CourseTopicViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CourseTopic.objects.select_related("section__course").prefetch_related(
        "lessons"
    )
    serializer_class = CourseTopicSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LessonSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["display_order", "duration", "title"]

    def get_queryset(self):
        return Lesson.objects.select_related(
            "topic__section__course"
        ).filter(publication_status=Lesson.PublicationStatus.PUBLISHED)


class LearningResourceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LearningResource.objects.all()
    serializer_class = LearningResourceSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["title", "created_at"]
