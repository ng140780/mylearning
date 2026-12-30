from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from courses.models import Course
from .models import AIGeneratedDraft


@override_settings(AI_PROVIDER="mock", AI_MODEL="mock-model")
class Phase9AITests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="staff",
            password="Strong-Password-123",
            is_staff=True,
        )
        self.learner = get_user_model().objects.create_user(
            username="learner",
            password="Strong-Password-123",
        )
        self.course = Course.objects.create(
            title="AI Context Course",
            slug="ai-context-course",
            description="A course used as AI context.",
            short_description="Context",
            estimated_duration=60,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        self.client = APIClient()

    def test_mock_generation_creates_review_draft_never_publishing(self):
        self.client.force_authenticate(self.staff)
        response = self.client.post(
            "/api/ai/requests/generate/",
            {
                "purpose": "course_outline",
                "instructions": "Create a beginner course.",
                "context": {"course_id": self.course.id},
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        draft = AIGeneratedDraft.objects.get(request_id=response.data["id"])
        self.assertEqual(draft.status, AIGeneratedDraft.Status.DRAFT)
        self.course.refresh_from_db()
        self.assertEqual(
            self.course.publication_status,
            Course.PublicationStatus.PUBLISHED,
        )

    def test_draft_edit_approval_and_import_are_explicit(self):
        self.client.force_authenticate(self.staff)
        generation = self.client.post(
            "/api/ai/requests/generate/",
            {"purpose": "course_outline", "context": {}},
            format="json",
        )
        draft = AIGeneratedDraft.objects.get(request_id=generation.data["id"])
        draft.edited_content = {
            "title": draft.title,
            "description": "Reviewed content",
            "short_description": "Reviewed",
            "objectives": ["Learn safely"],
            "estimated_duration": 45,
            "sections": [],
        }
        draft.save()

        preview = self.client.post(
            f"/api/ai/drafts/{draft.id}/preview/"
        )
        self.assertEqual(preview.status_code, 200)
        self.assertTrue(preview.data["valid"])

        approve = self.client.post(
            f"/api/ai/drafts/{draft.id}/approve/"
        )
        self.assertEqual(approve.status_code, 200)

        before = Course.objects.count()
        imported = self.client.post(
            f"/api/ai/drafts/{draft.id}/import_content/",
            {"target_type": "course"},
            format="json",
        )
        self.assertEqual(imported.status_code, 200)
        self.assertEqual(Course.objects.count(), before + 1)
        imported_course = Course.objects.get(pk=imported.data["import_id"])
        self.assertEqual(
            imported_course.publication_status,
            Course.PublicationStatus.DRAFT,
        )

        repeated = self.client.post(
            f"/api/ai/drafts/{draft.id}/import_content/",
            {"target_type": "course"},
            format="json",
        )
        self.assertEqual(repeated.status_code, 200)
        self.assertEqual(repeated.data["import_id"], imported_course.id)

    def test_disabled_provider_returns_safe_unavailable_response(self):
        self.client.force_authenticate(self.staff)
        with override_settings(AI_PROVIDER="disabled"):
            response = self.client.post(
                "/api/ai/requests/generate/",
                {"purpose": "lesson", "context": {}},
                format="json",
            )
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("AI_API_KEY", str(response.data))

    def test_assistant_is_learner_scoped_and_handles_unavailable_provider(self):
        self.client.force_authenticate(self.learner)
        created = self.client.post(
            "/api/ai/conversations/",
            {"lesson": None, "title": "My study assistant"},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        with override_settings(AI_PROVIDER="disabled"):
            message = self.client.post(
                f"/api/ai/conversations/{created.data['id']}/message/",
                {"message": "Explain this lesson"},
                format="json",
            )
        self.assertEqual(message.status_code, 200)
        self.assertFalse(message.data["assistant_available"])
        self.assertIn("unavailable", message.data["message"]["content"].lower())

    def test_learners_cannot_create_admin_templates_or_requests(self):
        self.client.force_authenticate(self.learner)
        template = self.client.post(
            "/api/ai/templates/",
            {
                "name": "Forbidden",
                "key": "forbidden",
                "purpose": "lesson",
                "system_prompt": "Test",
                "user_prompt_template": "Test",
            },
            format="json",
        )
        self.assertEqual(template.status_code, 403)
