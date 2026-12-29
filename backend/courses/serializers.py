from rest_framework import serializers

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
        ]

    def get_file_url(self, obj):
        request = self.context.get("request")
        if not obj.file:
            return None
        return request.build_absolute_uri(obj.file.url) if request else obj.file.url


class LessonSerializer(serializers.ModelSerializer):
    resources = serializers.SerializerMethodField()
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
        ]

    def get_resources(self, obj):
        resource_ids = []
        resources = LearningResource.objects.filter(
            content_type__model=obj._meta.model_name,
            object_id=obj.id,
        )
        return LearningResourceSerializer(
            resources, many=True, context=self.context
        ).data

    def get_course(self, obj):
        return obj.topic.section.course

    def get_course_slug(self, obj):
        return self.get_course(obj).slug

    def get_course_title(self, obj):
        return self.get_course(obj).title

    def get_ordered_course_lessons(self, obj):
        course = self.get_course(obj)
        return [
            lesson
            for section in course.sections.all().prefetch_related("topics__lessons")
            for topic in section.topics.all()
            for lesson in topic.lessons.all()
        ]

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
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = CourseTopic
        fields = ["id", "title", "description", "display_order", "lessons"]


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
        ]

    def get_thumbnail_url(self, obj):
        request = self.context.get("request")
        if not obj.thumbnail:
            return None
        return request.build_absolute_uri(obj.thumbnail.url) if request else obj.thumbnail.url

    def get_resources(self, obj):
        resources = LearningResource.objects.filter(
            content_type__model=obj._meta.model_name,
            object_id=obj.id,
        )
        return LearningResourceSerializer(
            resources, many=True, context=self.context
        ).data
