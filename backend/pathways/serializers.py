from django.utils.text import slugify
from rest_framework import serializers

from courses.models import Course
from courses.serializers import CourseListSerializer

from .models import LearningPathway, PathwayCourse, PathwayStage


class PathwayStageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PathwayStage
        fields = ["id", "title", "description", "display_order"]
        read_only_fields = ["id"]

    def validate_display_order(self, value):
        if value < 0:
            raise serializers.ValidationError("Display order cannot be negative.")
        return value


class PathwayCourseSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)
    stage = PathwayStageSerializer(read_only=True)
    course_id = serializers.PrimaryKeyRelatedField(
        source="course",
        queryset=Course.objects.filter(
            publication_status=Course.PublicationStatus.PUBLISHED
        ),
        write_only=True,
    )
    stage_id = serializers.PrimaryKeyRelatedField(
        source="stage",
        queryset=PathwayStage.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )

    class Meta:
        model = PathwayCourse
        fields = [
            "id",
            "course",
            "course_id",
            "stage",
            "stage_id",
            "display_order",
            "required",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        pathway = self.context.get("pathway")
        stage = attrs.get("stage")
        if stage and pathway and stage.pathway_id != pathway.id:
            raise serializers.ValidationError(
                {"stage_id": "The stage must belong to this pathway."}
            )
        return attrs


class PathwayListSerializer(serializers.ModelSerializer):
    course_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = LearningPathway
        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "thumbnail",
            "learning_objectives",
            "difficulty",
            "estimated_duration",
            "publication_status",
            "course_count",
            "created_at",
            "updated_at",
        ]


class PathwayDetailSerializer(PathwayListSerializer):
    stages = PathwayStageSerializer(many=True, read_only=True)
    course_links = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()

    class Meta(PathwayListSerializer.Meta):
        fields = PathwayListSerializer.Meta.fields + [
            "description",
            "stages",
            "course_links",
            "thumbnail_url",
        ]

    def get_course_links(self, obj):
        links = list(obj.course_links.all())
        request = self.context.get("request")
        if request is None or not request.user.is_staff:
            links = [
                link
                for link in links
                if link.course.publication_status
                == Course.PublicationStatus.PUBLISHED
            ]
        return PathwayCourseSerializer(
            links,
            many=True,
            context={**self.context, "pathway": obj},
        ).data

    def get_thumbnail_url(self, obj):
        request = self.context.get("request")
        if not obj.thumbnail:
            return None
        return request.build_absolute_uri(obj.thumbnail.url) if request else obj.thumbnail.url


class PathwayWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningPathway
        fields = [
            "title",
            "slug",
            "description",
            "short_description",
            "thumbnail",
            "learning_objectives",
            "difficulty",
            "estimated_duration",
            "publication_status",
        ]
        extra_kwargs = {"slug": {"required": False, "allow_blank": True}}

    def validate_learning_objectives(self, value):
        if not isinstance(value, list) or not all(
            isinstance(item, str) and item.strip() for item in value
        ):
            raise serializers.ValidationError(
                "Learning objectives must be a list of non-empty strings."
            )
        return value

    def create(self, validated_data):
        if not validated_data.get("slug"):
            validated_data["slug"] = slugify(validated_data["title"])
        if not validated_data["slug"]:
            raise serializers.ValidationError(
                {"slug": "A slug could not be generated from this pathway title."}
            )
        if LearningPathway.objects.filter(slug=validated_data["slug"]).exists():
            raise serializers.ValidationError(
                {"slug": "A pathway with this slug already exists."}
            )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        return super().update(instance, validated_data)
