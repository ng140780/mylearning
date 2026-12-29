from django.core.management import call_command
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.contrib.contenttypes.models import ContentType
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from pathways.models import LearningPathway
from programmes.models import AcademicProgramme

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

    def test_public_resource_upload_rejects_active_or_misidentified_files(self):
        executable_html = LearningResource(
            title="Unexpected HTML",
            file=SimpleUploadedFile("resource.html", b"<script>alert(1)</script>"),
        )
        with self.assertRaises(ValidationError):
            executable_html.full_clean()

        fake_pdf = LearningResource(
            title="Spoofed PDF",
            file=SimpleUploadedFile("resource.pdf", b"not a PDF"),
        )
        with self.assertRaises(ValidationError):
            fake_pdf.full_clean()

        valid_text = LearningResource(
            title="Safe code sample",
            file=SimpleUploadedFile("sample.py", b"print('hello')\n"),
        )
        valid_text.full_clean()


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

    def test_public_course_filters_and_nested_details_do_not_expose_drafts(self):
        draft_course = Course.objects.create(
            title="Private course",
            slug="private-course",
            description="Draft content.",
            short_description="Private.",
            estimated_duration=10,
            publication_status=Course.PublicationStatus.DRAFT,
        )
        section = self.course.sections.first()
        topic = section.topics.first()
        draft_lesson = Lesson.objects.create(
            topic=topic,
            title="Unpublished lesson",
            slug="unpublished-lesson",
            display_order=2,
            publication_status=Lesson.PublicationStatus.DRAFT,
        )
        public_client = self.client

        filtered = public_client.get(
            "/api/courses/?publication_status=draft"
        )
        self.assertEqual(filtered.data["count"], 1)
        self.assertEqual(filtered.data["results"][0]["slug"], self.course.slug)
        self.assertEqual(
            public_client.get(f"/api/courses/{draft_course.slug}/").status_code,
            404,
        )
        detail = public_client.get(f"/api/courses/{self.course.slug}/")
        lesson_slugs = [
            lesson["slug"]
            for section_data in detail.data["sections"]
            for topic_data in section_data["topics"]
            for lesson in topic_data["lessons"]
        ]
        self.assertNotIn(draft_lesson.slug, lesson_slugs)

    def test_public_resource_catalogue_hides_resources_for_draft_courses(self):
        draft_course = Course.objects.create(
            title="Private course",
            slug="private-course",
            description="Draft content.",
            short_description="Private.",
            estimated_duration=10,
            publication_status=Course.PublicationStatus.DRAFT,
        )
        course_type = ContentType.objects.get_for_model(Course)
        public_resource = LearningResource.objects.create(
            title="Public course resource",
            external_url="https://example.test/public",
            content_type=course_type,
            object_id=self.course.pk,
        )
        private_resource = LearningResource.objects.create(
            title="Draft course resource",
            external_url="https://example.test/private",
            content_type=course_type,
            object_id=draft_course.pk,
        )

        response = self.client.get("/api/courses/resources/")

        self.assertEqual(response.status_code, 200)
        resource_ids = {item["id"] for item in response.data["results"]}
        self.assertIn(public_resource.pk, resource_ids)
        self.assertNotIn(private_resource.pk, resource_ids)

    def test_course_sections_topics_and_lessons_hide_draft_course_content(self):
        draft_course = Course.objects.create(
            title="Private course",
            slug="private-course",
            description="Draft content.",
            short_description="Private.",
            estimated_duration=10,
            publication_status=Course.PublicationStatus.DRAFT,
        )
        draft_section = CourseSection.objects.create(
            course=draft_course,
            title="Private section",
            display_order=1,
        )

        sections = self.client.get("/api/courses/sections/")
        topics = self.client.get("/api/courses/topics/")
        lessons = self.client.get("/api/courses/lessons/")
        self.assertEqual(sections.status_code, 200)
        self.assertEqual(topics.status_code, 200)
        self.assertEqual(lessons.status_code, 200)
        self.assertNotIn(draft_section.pk, [item["id"] for item in sections.data["results"]])
        self.assertEqual(
            self.client.get(f"/api/courses/sections/{draft_section.pk}/").status_code,
            404,
        )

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


class DemoDataCommandTests(TestCase):
    def test_combined_demo_seed_is_repeatable(self):
        call_command("load_demo_data")
        first_counts = {
            "courses": Course.objects.count(),
            "lessons": Lesson.objects.count(),
        }

        first_counts["pathways"] = LearningPathway.objects.count()
        first_counts["programmes"] = AcademicProgramme.objects.count()

        call_command("load_demo_data")
        self.assertEqual(Course.objects.count(), first_counts["courses"])
        self.assertEqual(Lesson.objects.count(), first_counts["lessons"])
        self.assertEqual(LearningPathway.objects.count(), first_counts["pathways"])
        self.assertEqual(
            AcademicProgramme.objects.count(),
            first_counts["programmes"],
        )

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
