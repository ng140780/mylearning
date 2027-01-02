from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from courses.models import Course

from .models import AcademicProgramme, ProgrammeNode, ProgrammeNodeCourse


class AcademicProgrammeApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = get_user_model().objects.create_user(
            username="programme-staff",
            password="safe-test-password",
            is_staff=True,
        )
        self.client.force_authenticate(self.staff)
        self.programme = AcademicProgramme.objects.create(
            title="Bachelor of Computing",
            slug="bachelor-computing",
            description="A flexible programme.",
            qualification_type="Bachelor",
            publication_status=AcademicProgramme.PublicationStatus.PUBLISHED,
        )
        self.course = Course.objects.create(
            title="Web Foundations",
            slug="web-foundations",
            description="Learn web fundamentals.",
            short_description="Web basics.",
            estimated_duration=60,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )

    def create_node(self, title, node_type, parent=None, programme=None):
        response = self.client.post(
            "/api/programmes/nodes/",
            {
                "programme_id": (programme or self.programme).pk,
                "parent_id": parent.pk if parent else None,
                "title": title,
                "node_type": node_type,
                "description": "",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        return ProgrammeNode.objects.get(pk=response.data["id"])

    def test_programme_accepts_nested_configurable_node_types(self):
        level = self.create_node("Level 1", "Level")
        subject = self.create_node("Web Design", "Subject", parent=level)
        module = self.create_node("Web Foundations", "Module", parent=subject)

        response = self.client.get(f"/api/programmes/{self.programme.slug}/")
        self.assertEqual(response.status_code, 200)
        root = response.data["structure"][0]
        self.assertEqual(root["node_type"], "Level")
        self.assertEqual(root["children"][0]["node_type"], "Subject")
        self.assertEqual(
            root["children"][0]["children"][0]["id"],
            module.pk,
        )

    def test_circular_and_cross_programme_parent_assignments_are_rejected(self):
        root = self.create_node("Year 1", "Year")
        child = self.create_node("Semester 1", "Semester", parent=root)

        circular = self.client.patch(
            f"/api/programmes/nodes/{root.pk}/",
            {"parent_id": child.pk},
            format="json",
        )
        self.assertEqual(circular.status_code, 400)
        self.assertIn("parent_id", circular.data)

        other = AcademicProgramme.objects.create(
            title="Diploma",
            slug="diploma",
            description="Another programme.",
            qualification_type="Diploma",
        )
        foreign_parent = self.create_node("Stage 1", "Stage", programme=other)
        cross_programme = self.client.patch(
            f"/api/programmes/nodes/{child.pk}/",
            {"parent_id": foreign_parent.pk},
            format="json",
        )
        self.assertEqual(cross_programme.status_code, 400)

    def test_existing_course_can_be_assigned_to_node_and_removed(self):
        module = self.create_node("Web Module", "Module")
        added = self.client.post(
            f"/api/programmes/nodes/{module.pk}/courses/",
            {"course_id": self.course.pk},
            format="json",
        )
        self.assertEqual(added.status_code, 201)
        self.assertEqual(ProgrammeNodeCourse.objects.filter(course=self.course).count(), 1)

        removed = self.client.delete(
            f"/api/programmes/nodes/{module.pk}/courses/{added.data['id']}/"
        )
        self.assertEqual(removed.status_code, 204)
        self.assertFalse(ProgrammeNodeCourse.objects.exists())

    def test_node_reorder_requires_complete_sibling_list(self):
        first = self.create_node("Year 1", "Year")
        second = self.create_node("Year 2", "Year")
        invalid = self.client.post(
            f"/api/programmes/{self.programme.slug}/reorder-nodes/",
            {"parent_id": None, "ordered_node_ids": [first.pk]},
            format="json",
        )
        self.assertEqual(invalid.status_code, 400)
        valid = self.client.post(
            f"/api/programmes/{self.programme.slug}/reorder-nodes/",
            {"parent_id": None, "ordered_node_ids": [second.pk, first.pk]},
            format="json",
        )
        self.assertEqual(valid.status_code, 200)
        self.assertEqual(
            list(
                ProgrammeNode.objects.filter(programme=self.programme)
                .order_by("display_order")
                .values_list("pk", flat=True)
            ),
            [second.pk, first.pk],
        )

    def test_programme_archive_and_catalogue_filters(self):
        response = self.client.patch(
            f"/api/programmes/{self.programme.slug}/",
            {"publication_status": "archived"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/programmes/").data["count"], 0)
        self.assertEqual(
            self.client.get(f"/api/programmes/{self.programme.slug}/").status_code,
            200,
        )

    def test_programme_can_be_created_updated_and_deleted_through_api(self):
        created = self.client.post(
            "/api/programmes/",
            {
                "title": "Custom Certificate",
                "description": "A custom qualification.",
                "qualification_type": "Certificate",
                "duration": 8,
                "learning_objectives": ["Apply core skills"],
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        slug = created.data["slug"]
        updated = self.client.patch(
            f"/api/programmes/{slug}/",
            {"duration": 10},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["duration"], 10)
        deleted = self.client.delete(f"/api/programmes/{slug}/")
        self.assertEqual(deleted.status_code, 204)

    def test_public_users_only_read_published_programmes_and_cannot_edit_nodes(self):
        draft = AcademicProgramme.objects.create(
            title="Private programme",
            slug="private-programme",
            description="Not public.",
            qualification_type="Diploma",
        )
        public_client = APIClient()

        self.assertEqual(public_client.get("/api/programmes/").data["count"], 1)
        self.assertEqual(
            public_client.get("/api/programmes/?publication_status=draft").data[
                "count"
            ],
            1,
        )
        self.assertEqual(
            public_client.get(f"/api/programmes/{draft.slug}/").status_code,
            404,
        )
        self.assertEqual(
            public_client.post(
                "/api/programmes/nodes/",
                {
                    "programme_id": self.programme.pk,
                    "title": "Unauthorized node",
                    "node_type": "Level",
                    "description": "",
                },
                format="json",
            ).status_code,
            403,
        )
        self.assertEqual(
            public_client.post(
                f"/api/programmes/{self.programme.slug}/reorder-nodes/",
                {"parent_id": None, "ordered_node_ids": []},
                format="json",
            ).status_code,
            403,
        )

    def test_sample_command_is_repeatable_and_never_duplicates_courses(self):
        sample_course = Course.objects.create(
            title="Introduction to Web Development",
            slug="introduction-to-web-development",
            description="A canonical sample course.",
            short_description="Web development foundations.",
            estimated_duration=120,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        call_command("load_phase4_samples")
        first_counts = (
            AcademicProgramme.objects.count(),
            ProgrammeNode.objects.count(),
            Course.objects.count(),
        )
        call_command("load_phase4_samples")
        self.assertEqual(
            (
                AcademicProgramme.objects.count(),
                ProgrammeNode.objects.count(),
                Course.objects.count(),
            ),
            first_counts,
        )
        self.assertEqual(
            AcademicProgramme.objects.get(slug="bachelor-computer-science")
            .nodes.get(title="Year 1")
            .children.get(title="Semester 1")
            .children.get(title="Web Foundations")
            .course_links.get()
            .course_id,
            sample_course.id,
        )

    def test_uol_bsc_specialism_command_is_repeatable_and_reuses_courses(self):
        web_course = Course.objects.create(
            title="Web Development",
            slug="introduction-to-web-development",
            description="A reused canonical web course.",
            short_description="Web foundations.",
            estimated_duration=120,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        algorithms_course = Course.objects.create(
            title="Algorithms, Part I",
            slug="algorithms-part-i",
            description="Algorithms and data structures.",
            short_description="Algorithms.",
            estimated_duration=2880,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        call_command("load_uol_bsc_specialisms")
        first_nodes = ProgrammeNode.objects.filter(
            programme__slug="bachelor-computer-science"
        ).count()
        first_links = ProgrammeNodeCourse.objects.filter(
            node__programme__slug="bachelor-computer-science"
        ).count()
        call_command("load_uol_bsc_specialisms")
        self.assertEqual(
            ProgrammeNode.objects.filter(
                programme__slug="bachelor-computer-science"
            ).count(),
            first_nodes,
        )
        self.assertEqual(
            ProgrammeNodeCourse.objects.filter(
                node__programme__slug="bachelor-computer-science"
            ).count(),
            first_links,
        )
        bachelor = AcademicProgramme.objects.get(
            slug="bachelor-computer-science"
        )
        self.assertEqual(
            set(
                bachelor.nodes.filter(node_type="Specialism").values_list(
                    "title",
                    flat=True,
                )
            ),
            {
                "Web and Mobile Development",
                "Virtual Reality",
                "Games Development",
                "Physical Computing and the Internet of Things",
                "Data Science",
                "Machine Learning and Artificial Intelligence",
                "User Experience",
            },
        )
        year_one = bachelor.nodes.get(title="Year 1", node_type="Year")
        self.assertEqual(year_one.children.count(), 8)
        year_two = bachelor.nodes.get(title="Year 2", node_type="Year")
        self.assertEqual(year_two.children.count(), 8)
        year_three = bachelor.nodes.get(title="Year 3", node_type="Year")
        self.assertTrue(
            year_three.children.filter(
                title="Choose a Specialism",
                node_type="Specialism Choice",
            ).exists()
        )
