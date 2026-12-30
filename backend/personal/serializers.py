from rest_framework import serializers

from courses.models import Course, LearningResource, Lesson
from .models import Bookmark, LearningScheduleItem, LessonNote


class LessonNoteSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)
    lesson_slug = serializers.CharField(source="lesson.slug", read_only=True)

    class Meta:
        model = LessonNote
        fields = [
            "id",
            "lesson",
            "lesson_title",
            "lesson_slug",
            "title",
            "body",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


def target_content_type(target_type):
    from django.contrib.contenttypes.models import ContentType

    target_models = {
        "course": Course,
        "lesson": Lesson,
        "resource": LearningResource,
    }
    model = target_models.get(target_type)
    return ContentType.objects.get_for_model(model) if model else None


class BookmarkSerializer(serializers.ModelSerializer):
    target_type = serializers.CharField(write_only=True)
    target_id = serializers.IntegerField(write_only=True)
    target_title = serializers.SerializerMethodField()
    target_href = serializers.SerializerMethodField()

    class Meta:
        model = Bookmark
        fields = [
            "id",
            "target_type",
            "target_id",
            "target_title",
            "target_href",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_target_title(self, obj):
        return str(obj.content_object) if obj.content_object else "Unavailable"

    def get_target_href(self, obj):
        target = obj.content_object
        if isinstance(target, Course):
            return f"/courses/{target.slug}"
        if isinstance(target, Lesson):
            return f"/lessons/{target.id}"
        if isinstance(target, LearningResource):
            return "/resources"
        return None

    def validate(self, attrs):
        target_type = attrs["target_type"]
        target_id = attrs["target_id"]
        content_type = target_content_type(target_type)
        if content_type is None:
            raise serializers.ValidationError(
                {"target_type": "Choose course, lesson, or resource."}
            )
        model = content_type.model_class()
        if not model.objects.filter(pk=target_id).exists():
            raise serializers.ValidationError(
                {"target_id": "The selected learning object does not exist."}
            )
        request = self.context.get("request")
        if request and Bookmark.objects.filter(
            learner=request.user,
            content_type=content_type,
            object_id=target_id,
        ).exists():
            raise serializers.ValidationError(
                {"detail": "This learning object is already bookmarked."}
            )
        attrs["_content_type"] = content_type
        attrs["_object_id"] = target_id
        return attrs

    def create(self, validated_data):
        validated_data.pop("target_type")
        validated_data.pop("target_id")
        return Bookmark.objects.create(
            learner=self.context["request"].user,
            content_type=validated_data.pop("_content_type"),
            object_id=validated_data.pop("_object_id"),
        )


class LearningScheduleItemSerializer(serializers.ModelSerializer):
    target_type = serializers.CharField(write_only=True, required=False, allow_blank=True)
    target_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = LearningScheduleItem
        fields = [
            "id",
            "title",
            "notes",
            "target_date",
            "planned_minutes",
            "actual_minutes",
            "status",
            "target_type",
            "target_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        target_type = attrs.get("target_type")
        target_id = attrs.get("target_id")
        if bool(target_type) != bool(target_id):
            raise serializers.ValidationError(
                "Choose both target_type and target_id, or leave both empty."
            )
        if target_type:
            content_type = target_content_type(target_type)
            if content_type is None:
                raise serializers.ValidationError(
                    {"target_type": "Choose course, lesson, or resource."}
                )
            model = content_type.model_class()
            if not model.objects.filter(pk=target_id).exists():
                raise serializers.ValidationError(
                    {"target_id": "The selected learning object does not exist."}
                )
            attrs["_content_type"] = content_type
            attrs["_object_id"] = target_id
        elif "target_type" in attrs:
            attrs["_content_type"] = None
            attrs["_object_id"] = None
        return attrs

    def create(self, validated_data):
        validated_data.pop("target_type", None)
        validated_data.pop("target_id", None)
        validated_data.pop("learner", None)
        return LearningScheduleItem.objects.create(
            learner=self.context["request"].user,
            content_type=validated_data.pop("_content_type", None),
            object_id=validated_data.pop("_object_id", None),
            **validated_data,
        )

    def update(self, instance, validated_data):
        validated_data.pop("target_type", None)
        validated_data.pop("target_id", None)
        validated_data.pop("learner", None)
        if "_content_type" in validated_data:
            instance.content_type = validated_data.pop("_content_type")
            instance.object_id = validated_data.pop("_object_id")
        elif "target_type" not in self.initial_data and "target_id" not in self.initial_data:
            pass
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance
