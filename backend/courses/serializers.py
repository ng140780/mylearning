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
