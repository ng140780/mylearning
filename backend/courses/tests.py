from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .models import Course, CourseSection, CourseTopic, LearningResource, Lesson


class CourseModelTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title="Test Course",
            slug="test-course",
            description="A test course.",
            short_description="Test content",
            difficulty=Course.Difficulty.BEGINNER,
            estimated_duration=60,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        self.section = CourseSection.objects.create(
            course=self.course, title="One", display_order=1
        )
        self.topic = CourseTopic.objects.create(
            section=self.section, title="Basics", display_order=1
        )

    def test_course_hierarchy_relationships(self):
        lesson = Lesson.objects.create(
            topic=self.topic,
            title="First Lesson",
            slug="first-lesson",
            display_order=1,
            publication_status=Lesson.PublicationStatus.PUBLISHED,
        )
        self.assertEqual(self.course.sections.count(), 1)
        self.assertEqual(self.section.topics.count(), 1)
        self.assertEqual(self.topic.lessons.count(), 1)
        self.assertEqual(lesson.topic.section.course, self.course)

    def test_display_order_is_unique_at_each_level(self):
        CourseSection.objects.create(
            course=self.course, title="Duplicate", display_order=2
        )
        with self.assertRaises(IntegrityError):
            CourseSection.objects.create(
                course=self.course, title="Duplicate Order", display_order=2
            )

    def test_resource_requires_file_or_external_url(self):
        resource = LearningResource(title="Missing destination")
        with self.assertRaises(Exception):
            resource.full_clean()


class CourseAPITests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title="API Course",
            slug="api-course",
            description="A complete API test course.",
            short_description="API test",
            difficulty=Course.Difficulty.INTERMEDIATE,
            estimated_duration=90,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        section = CourseSection.objects.create(
            course=self.course, title="Section", display_order=1
        )
        topic = CourseTopic.objects.create(
            section=section, title="Topic", display_order=1
        )
        Lesson.objects.create(
            topic=topic,
            title="Lesson",
            slug="lesson",
            display_order=1,
            publication_status=Lesson.PublicationStatus.PUBLISHED,
            lesson_type=Lesson.LessonType.TEXT,
            content=[{"type": "paragraph", "text": "Test lesson"}],
        )

    def test_catalogue_search_and_difficulty_filter(self):
        response = self.client.get(
            reverse("course-list"),
            {"search": "API", "difficulty": "intermediate"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "api-course")

    def test_draft_course_is_hidden_from_default_catalogue(self):
        Course.objects.create(
            title="Draft",
            slug="draft",
            description="Draft",
            short_description="Draft",
            estimated_duration=10,
            publication_status=Course.PublicationStatus.DRAFT,
        )
        response = self.client.get(reverse("course-list"))
        slugs = [item["slug"] for item in response.data["results"]]
        self.assertNotIn("draft", slugs)

    def test_course_detail_contains_nested_curriculum(self):
        response = self.client.get(
            reverse("course-detail", kwargs={"slug": self.course.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["sections"][0]["topics"][0]["lessons"][0]["slug"], "lesson")

    def test_lesson_endpoint_hides_drafts(self):
        Lesson.objects.create(
            topic=self.course.sections.first().topics.first(),
            title="Draft lesson",
            slug="draft-lesson",
            display_order=2,
            publication_status=Lesson.PublicationStatus.DRAFT,
        )
        response = self.client.get(reverse("lesson-list"))
        slugs = [item["slug"] for item in response.data["results"]]
        self.assertNotIn("draft-lesson", slugs)


class SampleCourseCommandTests(TestCase):
    def test_command_is_idempotent(self):
        call_command("load_sample_course")
        call_command("load_sample_course")
        self.assertEqual(
            Course.objects.filter(
                slug="introduction-to-web-development"
            ).count(),
            1,
        )
        self.assertEqual(
            Lesson.objects.filter(
                topic__section__course__slug="introduction-to-web-development"
            ).count(),
            14,
        )
