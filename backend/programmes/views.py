from django.db import IntegrityError, transaction
from django.db.models import Count, F, Max
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from config.permissions import PublicReadStaffWrite
from courses.models import Course
from courses.serializers import CourseListSerializer

from .models import AcademicProgramme, ProgrammeNode
from .serializers import (
    AcademicProgrammeDetailSerializer,
    AcademicProgrammeListSerializer,
    AcademicProgrammeWriteSerializer,
    ProgrammeNodeCourseSerializer,
    ProgrammeNodeSerializer,
)


def is_valid_id_list(value):
    return (
        isinstance(value, list)
        and all(type(item) is int and item > 0 for item in value)
        and len(set(value)) == len(value)
    )


class AcademicProgrammeViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    lookup_field = "slug"
    lookup_value_regex = r"[-a-zA-Z0-9_]+"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description", "qualification_type"]
    ordering_fields = ["title", "duration", "created_at", "updated_at"]

    def get_queryset(self):
        queryset = AcademicProgramme.objects.annotate(
            node_count=Count("nodes", distinct=True),
            course_count=Count("nodes__course_links", distinct=True),
        ).prefetch_related(
            "nodes", "nodes__children", "nodes__course_links__course"
        ).order_by("title", "id")
        publication_status = self.request.query_params.get("publication_status")
        qualification_type = self.request.query_params.get("qualification_type")
        if self.request.user.is_staff and publication_status:
            queryset = queryset.filter(publication_status=publication_status)
        elif not self.request.user.is_staff:
            queryset = queryset.filter(
                publication_status=AcademicProgramme.PublicationStatus.PUBLISHED
            )
        elif self.action == "list":
            queryset = queryset.exclude(
                publication_status=AcademicProgramme.PublicationStatus.ARCHIVED
            )
        if qualification_type:
            queryset = queryset.filter(qualification_type__iexact=qualification_type)
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return AcademicProgrammeListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return AcademicProgrammeWriteSerializer
        return AcademicProgrammeDetailSerializer

    @action(detail=True, methods=["post"], url_path="reorder-nodes")
    def reorder_nodes(self, request, slug=None):
        programme = self.get_object()
        if not isinstance(request.data, dict):
            raise ValidationError({"detail": "Expected a JSON object."})
        parent_id = request.data.get("parent_id")
        ordered_node_ids = request.data.get("ordered_node_ids")
        if not is_valid_id_list(ordered_node_ids):
            raise ValidationError(
                {"ordered_node_ids": "Provide a list of unique node IDs."}
            )
        parent = None
        if parent_id is not None:
            if type(parent_id) is not int or parent_id < 1:
                raise ValidationError(
                    {"parent_id": "Provide a valid programme node ID or null."}
                )
            parent = ProgrammeNode.objects.filter(
                pk=parent_id, programme=programme
            ).first()
            if parent is None:
                raise ValidationError(
                    {"parent_id": "Parent must belong to this programme."}
                )
        siblings = ProgrammeNode.objects.filter(
            programme=programme, parent=parent
        ).order_by("display_order", "id")
        if set(siblings.values_list("pk", flat=True)) != set(ordered_node_ids):
            raise ValidationError(
                {"ordered_node_ids": "Provide every sibling node exactly once."}
            )
        with transaction.atomic():
            offset = len(ordered_node_ids) + max(
                siblings.values_list("display_order", flat=True), default=0
            ) + 1
            siblings.update(display_order=F("display_order") + offset)
            for position, node_id in enumerate(ordered_node_ids):
                siblings.filter(pk=node_id).update(display_order=position)
        return Response(
            ProgrammeNodeSerializer(
                ProgrammeNode.objects.filter(pk__in=ordered_node_ids).order_by(
                    "display_order", "id"
                ),
                many=True,
                context=self.get_serializer_context(),
            ).data
        )


class ProgrammeNodeViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = ProgrammeNodeSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title", "node_type"]

    def get_queryset(self):
        queryset = ProgrammeNode.objects.select_related(
            "programme", "parent"
        ).prefetch_related("course_links__course")
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                programme__publication_status=AcademicProgramme.PublicationStatus.PUBLISHED
            )
        programme_slug = self.request.query_params.get("programme")
        parent_id = self.request.query_params.get("parent_id")
        if programme_slug:
            queryset = queryset.filter(programme__slug=programme_slug)
        if parent_id == "root":
            queryset = queryset.filter(parent__isnull=True)
        elif parent_id:
            queryset = queryset.filter(parent_id=parent_id)
        return queryset

    def perform_create(self, serializer):
        # New nodes append to their sibling group by default so callers can
        # create multiple roots or children without managing positions first.
        programme = serializer.validated_data["programme"]
        parent = serializer.validated_data.get("parent")
        if "display_order" not in self.request.data:
            previous = ProgrammeNode.objects.filter(
                programme=programme, parent=parent
            ).aggregate(order=Max("display_order"))["order"]
            serializer.save(
                display_order=(previous if previous is not None else -1) + 1
            )
        else:
            serializer.save()

    @action(detail=True, methods=["get", "post"], url_path="courses")
    def courses(self, request, pk=None):
        node = self.get_object()
        if request.method == "GET":
            return Response(
                ProgrammeNodeCourseSerializer(
                    node.course_links.select_related("course").all(),
                    many=True,
                    context=self.get_serializer_context(),
                ).data
            )
        serializer = ProgrammeNodeCourseSerializer(
            data=request.data, context=self.get_serializer_context()
        )
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                previous_order = node.course_links.aggregate(
                    order=Max("display_order")
                )["order"]
                link = serializer.save(
                    node=node,
                    display_order=(
                        previous_order if previous_order is not None else -1
                    )
                    + 1,
                )
        except IntegrityError as error:
            raise ValidationError(
                {"course_id": "This course is already assigned to this node."}
            ) from error
        return Response(
            ProgrammeNodeCourseSerializer(
                link, context=self.get_serializer_context()
            ).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["delete"],
        url_path=r"courses/(?P<link_id>[^/.]+)",
    )
    def remove_course(self, request, pk=None, link_id=None):
        node = self.get_object()
        link = node.course_links.filter(pk=link_id).first()
        if link is None:
            return Response(
                {"detail": "Programme node course link not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        link.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="reorder-courses")
    def reorder_courses(self, request, pk=None):
        node = self.get_object()
        if not isinstance(request.data, dict):
            raise ValidationError({"detail": "Expected a JSON object."})
        ordered_ids = request.data.get("ordered_link_ids")
        if not is_valid_id_list(ordered_ids):
            raise ValidationError(
                {"ordered_link_ids": "Provide a list of unique course link IDs."}
            )
        links = node.course_links.all()
        if set(links.values_list("pk", flat=True)) != set(ordered_ids):
            raise ValidationError(
                {"ordered_link_ids": "Provide every course link exactly once."}
            )
        with transaction.atomic():
            offset = len(ordered_ids) + max(
                links.values_list("display_order", flat=True), default=0
            ) + 1
            links.update(display_order=F("display_order") + offset)
            for position, link_id in enumerate(ordered_ids):
                links.filter(pk=link_id).update(display_order=position)
        return Response(
            ProgrammeNodeCourseSerializer(
                node.course_links.select_related("course").all(),
                many=True,
                context=self.get_serializer_context(),
            ).data
        )


class CourseCatalogueViewSet(viewsets.ReadOnlyModelViewSet):
    """Published reusable courses offered by assignment interfaces."""

    permission_classes = [PublicReadStaffWrite]
    serializer_class = CourseListSerializer
    queryset = Course.objects.filter(
        publication_status=Course.PublicationStatus.PUBLISHED
    ).order_by("title")
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description", "short_description"]
    ordering_fields = ["title", "estimated_duration", "difficulty"]
