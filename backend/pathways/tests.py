from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from courses.models import Course

from .models import LearningPathway, PathwayCourse


class LearningPathwayApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = get_user_model().objects.create_user(
            username="pathway-staff",
            password="safe-test-password",
            is_staff=True,
        )
        self.client.force_authenticate(self.staff)
        self.course = Course.objects.create(
            title="Web Foundations",
            slug="web-foundations",
            description="Learn web fundamentals.",
            short_description="Web basics.",
            estimated_duration=60,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )

    def create_pathway(self, slug, title):
        return LearningPathway.objects.create(
            slug=slug,
            title=title,
            description=f"{title} description",
            publication_status=LearningPathway.PublicationStatus.PUBLISHED,
        )

    def test_course_is_reused_by_multiple_pathways_and_keeps_custom_order(self):
        first = self.create_pathway("frontend-path", "Frontend Path")
        second = self.create_pathway("web-path", "Web Path")
        stage_response = self.client.post(
            "/api/pathways/stages/",
            {"pathway": first.pk, "title": "Foundation", "description": ""},
            format="json",
        )
        self.assertEqual(stage_response.status_code, 201)
        first_response = self.client.post(
            f"/api/pathways/{first.slug}/courses/",
            {
                "course_id": self.course.pk,
                "stage_id": stage_response.data["id"],
            },
            format="json",
        )
        second_response = self.client.post(
            f"/api/pathways/{second.slug}/courses/",
            {"course_id": self.course.pk},
            format="json",
        )
        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(second_response.status_code, 201)
        self.assertEqual(self.course.learning_pathways.count(), 2)

        link = PathwayCourse.objects.get(pathway=first, course=self.course)
        self.assertEqual(link.stage_id, stage_response.data["id"])
        moved = self.client.post(
            f"/api/pathways/{first.slug}/reorder-courses/",
            {"ordered_link_ids": [link.pk]},
            format="json",
        )
        self.assertEqual(moved.status_code, 200)
        self.assertEqual(moved.data[0]["display_order"], 0)

    def test_duplicate_course_link_is_rejected(self):
        pathway = self.create_pathway("frontend-path", "Frontend Path")
        self.client.post(
            f"/api/pathways/{pathway.slug}/courses/",
            {"course_id": self.course.pk},
            format="json",
        )

        response = self.client.post(
            f"/api/pathways/{pathway.slug}/courses/",
            {"course_id": self.course.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(pathway.course_links.count(), 1)

    def test_pathway_can_be_created_updated_and_deleted_through_api(self):
        created = self.client.post(
            "/api/pathways/",
            {
                "title": "Learning Web Interfaces",
                "description": "A journey through interface development.",
                "learning_objectives": ["Build a web interface"],
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        slug = created.data["slug"]
        updated = self.client.patch(
            f"/api/pathways/{slug}/",
            {"short_description": "Updated summary"},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["short_description"], "Updated summary")
        deleted = self.client.delete(f"/api/pathways/{slug}/")
        self.assertEqual(deleted.status_code, 204)

    def test_pathway_catalogue_search_and_status_lifecycle(self):
        pathway = self.create_pathway("frontend-path", "Frontend Path")
        response = self.client.get("/api/pathways/?search=Frontend")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

        updated = self.client.patch(
            f"/api/pathways/{pathway.slug}/",
            {"publication_status": "archived"},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(
            self.client.get("/api/pathways/").data["count"],
            0,
        )
        self.assertEqual(
            self.client.get(f"/api/pathways/{pathway.slug}/").status_code,
            200,
        )

    def test_public_users_only_read_published_pathways_and_cannot_mutate(self):
        published = self.create_pathway("published-path", "Published Path")
        draft = LearningPathway.objects.create(
            slug="private-draft-path",
            title="Private Draft Path",
            description="Not public.",
        )
        public_client = APIClient()

        self.assertEqual(public_client.get("/api/pathways/").data["count"], 1)
        self.assertEqual(
            public_client.get("/api/pathways/?publication_status=draft").data[
                "count"
            ],
            1,
        )
        self.assertEqual(
            public_client.get(f"/api/pathways/{draft.slug}/").status_code,
            404,
        )
        self.assertEqual(
            public_client.post(
                f"/api/pathways/{published.slug}/courses/",
                {"course_id": self.course.pk},
                format="json",
            ).status_code,
            403,
        )
        self.assertEqual(
            public_client.post(
                "/api/pathways/stages/",
                {"pathway": published.pk, "title": "Unauthorized"},
                format="json",
            ).status_code,
            403,
        )
        self.assertEqual(
            public_client.patch(
                f"/api/pathways/{published.slug}/",
                {"publication_status": "archived"},
                format="json",
            ).status_code,
            403,
        )
