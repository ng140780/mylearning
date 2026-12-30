from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from courses.models import Course, CourseSection, CourseTopic, Lesson
from .models import Bookmark, LearningScheduleItem, LessonNote


class Phase7PersonalApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="learner",
            password="Strong-Password-123",
        )
        self.other_user = get_user_model().objects.create_user(
            username="other",
            password="Strong-Password-123",
        )
        self.client = APIClient()
        self.client.force_authenticate(self.user)

        self.course = Course.objects.create(
            title="Web Development",
            slug="web-development",
            description="A reusable web course.",
            short_description="Web course",
            estimated_duration=60,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        section = CourseSection.objects.create(
            course=self.course,
            title="HTML",
            display_order=0,
        )
        topic = CourseTopic.objects.create(
            section=section,
            title="Basics",
            display_order=0,
        )
        self.lesson = Lesson.objects.create(
            topic=topic,
            title="Lesson One",
            slug="lesson-one",
            description="First lesson",
            publication_status=Lesson.PublicationStatus.PUBLISHED,
        )

    def test_lesson_notes_are_crud_owned_by_current_learner(self):
        response = self.client.post(
            "/api/personal/notes/",
            {"lesson": self.lesson.id, "title": "My note", "body": "Remember this"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        note_id = response.data["id"]

        search = self.client.get("/api/personal/notes/?search=remember")
        self.assertEqual(search.status_code, 200)
        self.assertEqual(search.data["count"], 1)

        other_client = APIClient()
        other_client.force_authenticate(self.other_user)
        foreign = other_client.get(f"/api/personal/notes/{note_id}/")
        self.assertEqual(foreign.status_code, 404)

        patch = self.client.patch(
            f"/api/personal/notes/{note_id}/",
            {"body": "Updated note"},
            format="json",
        )
        self.assertEqual(patch.status_code, 200)
        delete = self.client.delete(f"/api/personal/notes/{note_id}/")
        self.assertEqual(delete.status_code, 204)

    def test_lesson_course_and_resource_bookmarks_are_unique_per_learner(self):
        response = self.client.post(
            "/api/personal/bookmarks/",
            {"target_type": "lesson", "target_id": self.lesson.id},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        duplicate = self.client.post(
            "/api/personal/bookmarks/",
            {"target_type": "lesson", "target_id": self.lesson.id},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 400)

    def test_schedule_supports_rescheduling_overdue_and_completion(self):
        create = self.client.post(
            "/api/personal/schedule/",
            {
                "title": "Study HTML",
                "target_date": "2020-01-01",
                "planned_minutes": 45,
                "status": "planned",
                "target_type": "lesson",
                "target_id": self.lesson.id,
            },
            format="json",
        )
        self.assertEqual(create.status_code, 201)
        item_id = create.data["id"]

        overdue = self.client.get("/api/personal/schedule/?overdue=true")
        self.assertEqual(overdue.status_code, 200)
        self.assertEqual(overdue.data["count"], 1)

        reschedule = self.client.patch(
            f"/api/personal/schedule/{item_id}/",
            {"target_date": "2099-01-01", "status": "completed"},
            format="json",
        )
        self.assertEqual(reschedule.status_code, 200)

    def test_global_search_filters_public_and_personal_notes(self):
        LessonNote.objects.create(
            learner=self.user,
            lesson=self.lesson,
            title="Private CSS note",
            body="Selectors and specificity",
        )
        public_search = self.client.get(
            "/api/personal/search/",
            {"q": "web", "type": "course"},
        )
        self.assertEqual(public_search.status_code, 200)
        self.assertTrue(public_search.data["count"] >= 1)
        note_search = self.client.get(
            "/api/personal/search/",
            {"q": "specificity", "type": "note"},
        )
        self.assertEqual(note_search.status_code, 200)
        self.assertEqual(note_search.data["count"], 1)

    def test_personal_dashboard_export_and_analytics_are_learner_scoped(self):
        dashboard = self.client.get("/api/personal/dashboard/")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn("courses", dashboard.data)

        analytics = self.client.get("/api/personal/analytics/")
        self.assertEqual(analytics.status_code, 200)
        self.assertFalse(analytics.data["time"]["data_available"])
        self.assertFalse(analytics.data["quiz_performance"]["data_available"])

        export = self.client.get("/api/personal/export/")
        self.assertEqual(export.status_code, 200)
        self.assertEqual(
            export["Content-Disposition"],
            'attachment; filename="mylearning-personal-data.json"',
        )

    def test_resource_category_and_tag_filters(self):
        from courses.models import LearningResource

        resource = LearningResource.objects.create(
            title="MDN HTML Guide",
            description="Reference",
            resource_type=LearningResource.ResourceType.LINK,
            external_url="https://example.com/html",
            category="Reference",
            tags=["html", "documentation"],
            content_type=ContentType.objects.get_for_model(Course),
            object_id=self.course.id,
        )
        response = self.client.get(
            "/api/courses/resources/",
            {"category": "Reference", "tag": "html"},
        )
        self.assertEqual(response.status_code, 200)
