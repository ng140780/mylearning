from django.db import IntegrityError, transaction
from django.db.models import Count, F, Max
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from config.permissions import PublicReadStaffWrite
from .models import LearningPathway, PathwayStage
from .serializers import (
    PathwayCourseSerializer,
    PathwayDetailSerializer,
    PathwayListSerializer,
    PathwayStageSerializer,
    PathwayWriteSerializer,
)


def is_valid_id_list(value):
    return (
        isinstance(value, list)
        and all(type(item) is int and item > 0 for item in value)
        and len(set(value)) == len(value)
    )


class LearningPathwayViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    lookup_field = "slug"
    lookup_value_regex = r"[-a-zA-Z0-9_]+"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description", "short_description"]
    ordering_fields = ["title", "estimated_duration", "created_at", "updated_at"]

    def get_queryset(self):
        queryset = LearningPathway.objects.annotate(
            course_count=Count("course_links", distinct=True)
        ).prefetch_related("stages", "course_links__course").order_by("title", "id")
        publication_status = self.request.query_params.get("publication_status")
        difficulty = self.request.query_params.get("difficulty")
        if self.request.user.is_staff and publication_status:
            queryset = queryset.filter(publication_status=publication_status)
        elif not self.request.user.is_staff:
            queryset = queryset.filter(
                publication_status=LearningPathway.PublicationStatus.PUBLISHED
            )
        elif self.action == "list":
            queryset = queryset.exclude(
                publication_status=LearningPathway.PublicationStatus.ARCHIVED
            )
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return PathwayListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return PathwayWriteSerializer
        return PathwayDetailSerializer

    @action(detail=True, methods=["get", "post"], url_path="courses")
    def courses(self, request, slug=None):
        pathway = self.get_object()
        if request.method == "GET":
            serializer = PathwayCourseSerializer(
                pathway.course_links.select_related("course", "stage").all(),
                many=True,
                context={**self.get_serializer_context(), "pathway": pathway},
            )
            return Response(serializer.data)

        serializer = PathwayCourseSerializer(
            data=request.data,
            context={**self.get_serializer_context(), "pathway": pathway},
        )
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                previous_order = pathway.course_links.aggregate(
                    order=Max("display_order")
                )["order"]
                link = serializer.save(
                    pathway=pathway,
                    display_order=(
                        previous_order if previous_order is not None else -1
                    )
                    + 1,
                )
        except IntegrityError as error:
            raise ValidationError(
                {"course_id": "This course is already included in the pathway."}
            ) from error
        return Response(
            PathwayCourseSerializer(
                link,
                context={**self.get_serializer_context(), "pathway": pathway},
            ).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["patch", "delete"],
        url_path=r"courses/(?P<link_id>[^/.]+)",
    )
    def course_link(self, request, slug=None, link_id=None):
        pathway = self.get_object()
        link = pathway.course_links.filter(pk=link_id).first()
        if link is None:
            return Response(
                {"detail": "Pathway course link not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if request.method == "DELETE":
            link.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = PathwayCourseSerializer(
            link,
            data=request.data,
            partial=True,
            context={**self.get_serializer_context(), "pathway": pathway},
        )
        serializer.is_valid(raise_exception=True)
        try:
            serializer.save()
        except IntegrityError as error:
            raise ValidationError(
                {"course_id": "This course is already included in the pathway."}
            ) from error
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="reorder-stages")
    def reorder_stages(self, request, slug=None):
        pathway = self.get_object()
        if not isinstance(request.data, dict):
            raise ValidationError({"detail": "Expected a JSON object."})
        stage_ids = request.data.get("ordered_stage_ids")
        if not is_valid_id_list(stage_ids):
            raise ValidationError(
                {"ordered_stage_ids": "Provide a list of unique pathway stage IDs."}
            )
        stages = pathway.stages.all()
        if set(stages.values_list("pk", flat=True)) != set(stage_ids):
            raise ValidationError(
                {"ordered_stage_ids": "Provide every pathway stage exactly once."}
            )
        with transaction.atomic():
            offset = max(stages.values_list("display_order", flat=True), default=0) + len(
                stage_ids
            ) + 1
            stages.update(display_order=F("display_order") + offset)
            for position, stage_id in enumerate(stage_ids):
                stages.filter(pk=stage_id).update(display_order=position)
        return Response(
            PathwayStageSerializer(
                pathway.stages.all(), many=True, context=self.get_serializer_context()
            ).data
        )

    @action(detail=True, methods=["post"], url_path="reorder-courses")
    def reorder_courses(self, request, slug=None):
        pathway = self.get_object()
        if not isinstance(request.data, dict):
            raise ValidationError({"detail": "Expected a JSON object."})
        link_ids = request.data.get("ordered_link_ids")
        if not is_valid_id_list(link_ids):
            raise ValidationError(
                {"ordered_link_ids": "Provide a list of unique pathway course IDs."}
            )
        links = list(pathway.course_links.filter(pk__in=link_ids))
        if {link.pk for link in links} != set(link_ids):
            raise ValidationError(
                {"ordered_link_ids": "The list must contain every pathway course exactly once."}
            )
        with transaction.atomic():
            # Move positions out of the occupied range before assigning the
            # final sequence, preserving unique order constraints at each write.
            offset = max((link.display_order for link in links), default=0) + len(links) + 1
            pathway.course_links.update(display_order=F("display_order") + offset)
            for position, link_id in enumerate(link_ids):
                pathway.course_links.filter(pk=link_id).update(display_order=position)
        return Response(
            PathwayCourseSerializer(
                pathway.course_links.select_related("course", "stage").all(),
                many=True,
                context={**self.get_serializer_context(), "pathway": pathway},
            ).data
        )


class PathwayStageViewSet(viewsets.ModelViewSet):
    permission_classes = [PublicReadStaffWrite]
    serializer_class = PathwayStageSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "title"]

    def get_queryset(self):
        queryset = PathwayStage.objects.select_related("pathway")
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                pathway__publication_status=LearningPathway.PublicationStatus.PUBLISHED
            )
        pathway_slug = self.request.query_params.get("pathway")
        if pathway_slug:
            queryset = queryset.filter(pathway__slug=pathway_slug)
        return queryset

    def perform_create(self, serializer):
        pathway_id = self.request.data.get("pathway")
        if not pathway_id:
            raise ValidationError({"pathway": "A pathway ID is required."})
        pathway = get_object_or_404(LearningPathway, pk=pathway_id)
        if "display_order" not in self.request.data:
            previous = PathwayStage.objects.filter(
                pathway=pathway
            ).aggregate(order=Max("display_order"))["order"]
            serializer.save(
                pathway=pathway,
                display_order=(previous if previous is not None else -1) + 1,
            )
        else:
            serializer.save(pathway=pathway)
