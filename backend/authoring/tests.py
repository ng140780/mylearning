from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from activities.models import LearningActivity
from courses.models import Course, CourseSection, CourseTopic, Lesson


class Phase8AuthoringTests(TestCase):
    def setUp(self):
        self.learner = get_user_model().objects.create_user(
            username="learner",
            password="Strong-Password-123",
        )
        self.staff = get_user_model().objects.create_user(
            username="staff",
            password="Strong-Password-123",
            is_staff=True,
        )
        self.client = APIClient()
        self.course = Course.objects.create(
            title="Authoring Course",
            slug="authoring-course",
            description="A course for authoring tests.",
            short_description="Authoring",
            estimated_duration=60,
            publication_status=Course.PublicationStatus.DRAFT,
            learning_objectives=["Understand authoring"],
        )

    def test_authoring_dashboard_requires_staff(self):
        self.client.force_authenticate(self.learner)
        denied = self.client.get("/api/authoring/dashboard/")
        self.assertEqual(denied.status_code, 403)

        self.client.force_authenticate(self.staff)
        allowed = self.client.get("/api/authoring/dashboard/")
        self.assertEqual(allowed.status_code, 200)
        self.assertIn("totals", allowed.data)

    def test_staff_can_edit_duplicate_publish_and_archive_course(self):
        self.client.force_authenticate(self.staff)
        section = CourseSection.objects.create(
            course=self.course,
            title="Section",
            display_order=0,
        )
        topic = CourseTopic.objects.create(
            section=section,
            title="Topic",
            display_order=0,
        )
        Lesson.objects.create(
            topic=topic,
            title="Lesson",
            slug="lesson",
            description="Lesson description",
            publication_status=Lesson.PublicationStatus.PUBLISHED,
        )

        update = self.client.patch(
            "/api/courses/authoring-course/",
            {"short_description": "Updated summary"},
            format="json",
        )
        self.assertEqual(update.status_code, 200)

        validation = self.client.get(
            "/api/courses/authoring-course/validate_content/"
        )
        self.assertEqual(validation.status_code, 200)
        self.assertTrue(validation.data["valid"])

        publish = self.client.post("/api/courses/authoring-course/publish/")
        self.assertEqual(publish.status_code, 200)
        self.assertEqual(publish.data["publication_status"], "published")

        duplicate = self.client.post(
            "/api/courses/authoring-course/duplicate/"
        )
        self.assertEqual(duplicate.status_code, 201)
        self.assertEqual(
            Course.objects.filter(title="Authoring Course (Copy)").count(),
            1,
        )

        archive = self.client.post("/api/courses/authoring-course/archive/")
        self.assertEqual(archive.status_code, 200)
        self.assertEqual(archive.data["publication_status"], "archived")

    def test_course_publish_rejects_incomplete_content(self):
        self.client.force_authenticate(self.staff)
        response = self.client.post("/api/courses/authoring-course/publish/")
        self.assertEqual(response.status_code, 400)
        self.assertIn("issues", response.data)

    def test_activity_validation_is_staff_only(self):
        LearningActivity.objects.create(
            title="Incomplete quiz",
            slug="incomplete-quiz",
            activity_type=LearningActivity.ActivityType.QUIZ,
            publication_status=LearningActivity.PublicationStatus.DRAFT,
        )
        self.client.force_authenticate(self.learner)
        denied = self.client.post("/api/activities/incomplete-quiz/archive/")
        self.assertEqual(denied.status_code, 403)

        self.client.force_authenticate(self.staff)
        validation = self.client.get(
            "/api/activities/incomplete-quiz/validate_content/"
        )
        self.assertEqual(validation.status_code, 200)
        self.assertFalse(validation.data["valid"])

    def test_section_creation_appends_after_existing_positions(self):
        self.client.force_authenticate(self.staff)
        existing = CourseSection.objects.create(
            course=self.course,
            title="Existing",
            display_order=5,
        )
        response = self.client.post(
            "/api/courses/sections/",
            {
                "course": self.course.id,
                "title": "Browser regression",
                "description": "",
                "display_order": 5,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        created = CourseSection.objects.get(title="Browser regression")
        self.assertEqual(created.display_order, 6)
        self.assertEqual(existing.display_order, 5)

    def test_assignment_creation_does_not_raise_decimal_name_error(self):
        self.client.force_authenticate(self.staff)
        response = self.client.post(
            "/api/activities/",
            {
                "title": "Browser test assignment",
                "activity_type": "assignment",
                "description": "",
                "instructions": "",
                "publication_status": "draft",
                "maximum_marks": "10",
                "completion_requirements": {},
                "requirements": [],
                "maximum_attempts": 0,
                "allow_late_submission": False,
                "placements": [],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
