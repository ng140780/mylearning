from rest_framework import serializers

from activities.serializers import visible_activity_placements

from .models import Course, CourseSection, CourseTopic, LearningResource, Lesson


class LearningResourceSerializer(serializers.ModelSerializer):
    """Serializes either an uploaded resource or an external resource link."""

    file_url = serializers.SerializerMethodField()

    class Meta:
        model = LearningResource
        fields = [
            "id",
            "title",
            "description",
            "resource_type",
            "file",
            "file_url",
            "external_url",
            "metadata",
            "category",
            "tags",
        ]

    def get_file_url(self, obj):
        request = self.context.get("request")
        if not obj.file:
            return None
        return request.build_absolute_uri(obj.file.url) if request else obj.file.url


class LessonSerializer(serializers.ModelSerializer):
    resources = serializers.SerializerMethodField()
    activities = serializers.SerializerMethodField()
    topic_title = serializers.CharField(source="topic.title", read_only=True)
    section_title = serializers.CharField(
        source="topic.section.title", read_only=True
    )
    course_slug = serializers.SerializerMethodField()
    course_title = serializers.SerializerMethodField()
    previous_lesson_id = serializers.SerializerMethodField()
    next_lesson_id = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "lesson_type",
            "content",
            "video_url",
            "duration",
            "display_order",
            "publication_status",
            "topic_title",
            "section_title",
            "course_slug",
            "course_title",
            "previous_lesson_id",
            "next_lesson_id",
            "resources",
            "activities",
        ]

    def get_resources(self, obj):
        return LearningResourceSerializer(
            obj.learning_resources.all(),
            many=True,
            context=self.context,
        ).data

    def get_activities(self, obj):
        return visible_activity_placements(obj, self.context)

    def get_course(self, obj):
        return obj.topic.section.course

    def get_course_slug(self, obj):
        return self.get_course(obj).slug

    def get_course_title(self, obj):
        return self.get_course(obj).title

    def get_ordered_course_lessons(self, obj):
        course = self.get_course(obj)
        cache = self.context.setdefault("_course_ordered_lessons", {})
        cache_key = (course.pk, bool(self.context.get("request") and self.context["request"].user.is_staff))
        if cache_key not in cache:
            lessons = Lesson.objects.filter(topic__section__course=course)
            request = self.context.get("request")
            if request is None or not request.user.is_staff:
                lessons = lessons.filter(
                    publication_status=Lesson.PublicationStatus.PUBLISHED
                )
            cache[cache_key] = list(
                lessons.order_by(
                    "topic__section__display_order",
                    "topic__section_id",
                    "topic__display_order",
                    "topic_id",
                    "display_order",
                    "id",
                )
            )
        return cache[cache_key]

    def get_previous_lesson_id(self, obj):
        lessons = self.get_ordered_course_lessons(obj)
        index = next((i for i, item in enumerate(lessons) if item.id == obj.id), -1)
        return lessons[index - 1].id if index > 0 else None

    def get_next_lesson_id(self, obj):
        lessons = self.get_ordered_course_lessons(obj)
        index = next((i for i, item in enumerate(lessons) if item.id == obj.id), -1)
        if index >= 0 and index + 1 < len(lessons):
            return lessons[index + 1].id
        return None


class CourseTopicSerializer(serializers.ModelSerializer):
    lessons = serializers.SerializerMethodField()

    class Meta:
        model = CourseTopic
        fields = ["id", "title", "description", "display_order", "lessons"]

    def get_lessons(self, obj):
        lessons = list(obj.lessons.all())
        request = self.context.get("request")
        if request is None or not request.user.is_staff:
            lessons = [
                lesson
                for lesson in lessons
                if lesson.publication_status == Lesson.PublicationStatus.PUBLISHED
            ]
        return LessonSerializer(
            lessons,
            many=True,
            context=self.context,
        ).data


class CourseSectionSerializer(serializers.ModelSerializer):
    topics = CourseTopicSerializer(many=True, read_only=True)

    class Meta:
        model = CourseSection
        fields = ["id", "title", "description", "display_order", "topics"]


class CourseListSerializer(serializers.ModelSerializer):
    """Compact representation for catalogue cards."""

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "thumbnail",
            "difficulty",
            "learning_objectives",
            "estimated_duration",
            "publication_status",
        ]


class CourseDetailSerializer(serializers.ModelSerializer):
    sections = CourseSectionSerializer(many=True, read_only=True)
    thumbnail_url = serializers.SerializerMethodField()
    resources = serializers.SerializerMethodField()
    activities = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "short_description",
            "thumbnail",
            "thumbnail_url",
            "difficulty",
            "learning_objectives",
            "estimated_duration",
            "publication_status",
            "created_at",
            "updated_at",
            "sections",
            "resources",
            "activities",
        ]

    def get_thumbnail_url(self, obj):
        request = self.context.get("request")
        if not obj.thumbnail:
            return None
        return request.build_absolute_uri(obj.thumbnail.url) if request else obj.thumbnail.url

    def get_resources(self, obj):
        return LearningResourceSerializer(
            obj.learning_resources.all(),
            many=True,
            context=self.context,
        ).data

    def get_activities(self, obj):
        return visible_activity_placements(obj, self.context)


class CourseWriteSerializer(serializers.ModelSerializer):
    """Staff authoring representation for the complete course metadata."""

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "short_description",
            "thumbnail",
            "difficulty",
            "learning_objectives",
            "estimated_duration",
            "publication_status",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Title is required.")
        return value.strip()

    def validate_learning_objectives(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Learning objectives must be a list.")
        if any(not isinstance(item, str) or not item.strip() for item in value):
            raise serializers.ValidationError(
                "Each learning objective must be a non-empty string."
            )
        return value

    def validate_estimated_duration(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Estimated duration must be greater than zero."
            )
        return value


class CourseSectionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseSection
        fields = ["id", "course", "title", "description", "display_order"]
        read_only_fields = ["id", "display_order"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Section title is required.")
        return value.strip()


class CourseTopicWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseTopic
        fields = ["id", "section", "title", "description", "display_order"]
        read_only_fields = ["id", "display_order"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Topic title is required.")
        return value.strip()


class LessonWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            "id",
            "topic",
            "title",
            "slug",
            "description",
            "lesson_type",
            "content",
            "video_url",
            "duration",
            "display_order",
            "publication_status",
        ]
        read_only_fields = ["id", "display_order"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Lesson title is required.")
        return value.strip()

    def validate_content(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Lesson content must be a list.")
        allowed_types = {"heading", "paragraph", "list", "code", "image", "link"}
        for block in value:
            if not isinstance(block, dict) or block.get("type") not in allowed_types:
                raise serializers.ValidationError(
                    "Lesson content contains an unsupported block type."
                )
        return value


class LearningResourceWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningResource
        fields = [
            "id",
            "title",
            "description",
            "resource_type",
            "file",
            "external_url",
            "metadata",
            "category",
            "tags",
            "content_type",
            "object_id",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Resource title is required.")
        return value.strip()

    def validate(self, attrs):
        file_value = attrs.get("file", getattr(self.instance, "file", None))
        external_url = attrs.get(
            "external_url",
            getattr(self.instance, "external_url", ""),
        )
        if not file_value and not external_url:
            raise serializers.ValidationError(
                {"external_url": "Provide an uploaded file or external URL."}
            )
        tags = attrs.get("tags", getattr(self.instance, "tags", []))
        if not isinstance(tags, list) or not all(
            isinstance(tag, str) and tag.strip() for tag in tags
        ):
            raise serializers.ValidationError(
                {"tags": "Tags must be a list of non-empty strings."}
            )
        content_type = attrs.get(
            "content_type",
            getattr(self.instance, "content_type", None),
        )
        object_id = attrs.get(
            "object_id",
            getattr(self.instance, "object_id", None),
        )
        if (content_type is None) != (object_id is None):
            raise serializers.ValidationError(
                {"object_id": "Resource attachments require both content type and object ID."}
            )
        return attrs
