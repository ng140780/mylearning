from django.core.management.base import BaseCommand

from courses.models import Course
from pathways.models import LearningPathway, PathwayCourse, PathwayStage
from programmes.models import AcademicProgramme, ProgrammeNode, ProgrammeNodeCourse


class Command(BaseCommand):
    help = "Load idempotent example learning pathways and academic programmes."

    def handle(self, *args, **options):
        web_course = Course.objects.filter(
            slug="introduction-to-web-development",
            publication_status=Course.PublicationStatus.PUBLISHED,
        ).first()

        frontend, _ = LearningPathway.objects.update_or_create(
            slug="frontend-developer",
            defaults={
                "title": "Frontend Developer",
                "description": (
                    "A focused learning journey through browser-based web "
                    "development, from foundations to a practical portfolio."
                ),
                "short_description": "Build skills for developing modern web interfaces.",
                "learning_objectives": [
                    "Explain how browser-based applications work.",
                    "Build and style accessible web pages.",
                ],
                "difficulty": LearningPathway.Difficulty.BEGINNER,
                "estimated_duration": web_course.estimated_duration if web_course else 0,
                "publication_status": LearningPathway.PublicationStatus.PUBLISHED,
            },
        )
        foundations, _ = PathwayStage.objects.update_or_create(
            pathway=frontend,
            display_order=0,
            defaults={
                "title": "Web foundations",
                "description": "Understand the browser and the core web technologies.",
            },
        )
        PathwayStage.objects.update_or_create(
            pathway=frontend,
            display_order=1,
            defaults={
                "title": "Practical application",
                "description": "Apply the concepts in a complete project.",
            },
        )
        if web_course:
            PathwayCourse.objects.update_or_create(
                pathway=frontend,
                course=web_course,
                defaults={"stage": foundations, "display_order": 0, "required": True},
            )

        python_pathway, _ = LearningPathway.objects.update_or_create(
            slug="python-for-everyday-tasks",
            defaults={
                "title": "Python for Everyday Tasks",
                "description": (
                    "A practical pathway for learning Python automation and "
                    "small everyday scripting tasks."
                ),
                "short_description": "A practical route into useful Python scripting.",
                "learning_objectives": [
                    "Use Python to automate small repetitive tasks.",
                    "Read and write simple scripts safely.",
                ],
                "difficulty": LearningPathway.Difficulty.BEGINNER,
                "estimated_duration": 240,
                "publication_status": LearningPathway.PublicationStatus.PUBLISHED,
            },
        )
        # The available web-development course does not fit the Python topic,
        # so the pathway stays empty rather than linking unrelated content.
        PathwayStage.objects.update_or_create(
            pathway=python_pathway,
            display_order=0,
            defaults={
                "title": "Python basics",
                "description": "Introduction to the language and small scripts.",
            },
        )

        bachelor = self._programme(
            "bachelor-computer-science",
            "Bachelor of Computer Science",
            "Bachelor",
            "A configurable undergraduate programme using a year-based structure.",
        )
        uol_hierarchy_exists = (
            bachelor.nodes.filter(title="Year 3", node_type="Year").exists()
            and bachelor.nodes.filter(
                title="Choose a Specialism",
                node_type="Specialism Choice",
            ).exists()
        )
        if not uol_hierarchy_exists:
            year_one = self._node(bachelor, None, "Year 1", "Year", 0)
            semester_one = self._node(
                bachelor,
                year_one,
                "Semester 1",
                "Semester",
                0,
            )
            module = self._node(
                bachelor,
                semester_one,
                "Web Foundations",
                "Module",
                0,
            )
            self._node(
                bachelor,
                module,
                "Core concepts",
                "Topic",
                0,
            )
            if web_course:
                ProgrammeNodeCourse.objects.update_or_create(
                    node=module,
                    course=web_course,
                    defaults={"display_order": 0},
                )

        diploma = self._programme(
            "diploma-in-digital-design",
            "Diploma in Digital Design",
            "Diploma",
            "A qualification organized by configurable levels and subjects.",
        )
        level = self._node(diploma, None, "Level 1", "Level", 0)
        subject = self._node(diploma, level, "Web Interfaces", "Subject", 0)
        self._node(diploma, subject, "Web Foundations", "Module", 0)

        self.stdout.write(self.style.SUCCESS("Phase 4 sample data is ready."))
        if not web_course:
            self.stdout.write(
                self.style.WARNING(
                    "No published web-development course was found. Sample structures have no course links."
                )
            )

    @staticmethod
    def _programme(slug, title, qualification_type, description):
        programme, _ = AcademicProgramme.objects.update_or_create(
            slug=slug,
            defaults={
                "title": title,
                "qualification_type": qualification_type,
                "description": description,
                "learning_objectives": [],
                "duration": 36 if qualification_type == "Bachelor" else 12,
                "publication_status": AcademicProgramme.PublicationStatus.PUBLISHED,
            },
        )
        return programme

    @staticmethod
    def _node(programme, parent, title, node_type, order):
        node, _ = ProgrammeNode.objects.update_or_create(
            programme=programme,
            parent=parent,
            title=title,
            defaults={"node_type": node_type, "display_order": order},
        )
        return node
