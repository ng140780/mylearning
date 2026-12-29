from django.core.management.base import BaseCommand
from django.utils.text import slugify

from django.contrib.contenttypes.models import ContentType

from courses.models import (
    Course,
    CourseSection,
    CourseTopic,
    LearningResource,
    Lesson,
)


class Command(BaseCommand):
    help = "Load the repeatable Introduction to Web Development demonstration course."

    def handle(self, *args, **options):
        course, created = Course.objects.update_or_create(
            slug="introduction-to-web-development",
            defaults={
                "title": "Introduction to Web Development",
                "description": (
                    "Build a practical foundation in HTML, CSS and JavaScript, "
                    "then combine the concepts in a personal portfolio project."
                ),
                "short_description": (
                    "Learn the fundamentals of modern web development with "
                    "structured lessons and a practical project."
                ),
                "difficulty": Course.Difficulty.BEGINNER,
                "learning_objectives": [
                    "Understand how browsers, HTML, CSS and JavaScript work together.",
                    "Structure accessible web pages with semantic HTML.",
                    "Create responsive layouts with CSS.",
                    "Use JavaScript variables, functions and the DOM.",
                    "Build a personal portfolio website.",
                ],
                "estimated_duration": 540,
                "publication_status": Course.PublicationStatus.PUBLISHED,
            },
        )

        sections = [
            (
                "Introduction to Web Development",
                [
                    ("What is Web Development?", 18),
                    ("How the Web Works", 22),
                    ("Frontend vs Backend", 20),
                ],
            ),
            (
                "HTML Fundamentals",
                [
                    ("HTML Document Structure", 24),
                    ("Common HTML Elements", 26),
                    ("Forms and Semantic HTML", 28),
                ],
            ),
            (
                "CSS Fundamentals",
                [
                    ("CSS Selectors", 18),
                    ("Box Model", 22),
                    ("Flexbox", 25),
                ],
            ),
            (
                "JavaScript Fundamentals",
                [
                    ("Variables and Data Types", 28),
                    ("Functions", 30),
                    ("DOM Manipulation", 34),
                ],
            ),
            (
                "Practical Project",
                [
                    ("Project Introduction", 20),
                    ("Building a Personal Portfolio Website", 75),
                ],
            ),
        ]

        for section_index, (section_title, lessons) in enumerate(sections, start=1):
            section, _ = CourseSection.objects.update_or_create(
                course=course,
                display_order=section_index,
                defaults={"title": section_title},
            )

            topic, _ = CourseTopic.objects.update_or_create(
                section=section,
                display_order=1,
                defaults={
                    "title": section_title,
                    "description": f"Learn the core concepts in {section_title}.",
                },
            )

            for lesson_index, (lesson_title, duration) in enumerate(
                lessons, start=1
            ):
                Lesson.objects.update_or_create(
                    topic=topic,
                    slug=slugify(lesson_title),
                    defaults={
                        "title": lesson_title,
                        "description": (
                            f"This lesson introduces {lesson_title.lower()} "
                            "through explanations and practical examples."
                        ),
                        "lesson_type": (
                            "video" if lesson_title == "Box Model" else "mixed"
                        ),
                        "video_url": "",
                        "duration": duration,
                        "display_order": lesson_index,
                        "publication_status": Lesson.PublicationStatus.PUBLISHED,
                        "content": self.lesson_content(lesson_title),
                    },
                )

        course_content_type = ContentType.objects.get_for_model(course)
        LearningResource.objects.update_or_create(
            content_type=course_content_type,
            object_id=course.id,
            title="MDN Web Development Learning Area",
            defaults={
                "description": "A dependable external reference for HTML, CSS and JavaScript.",
                "resource_type": LearningResource.ResourceType.LINK,
                "external_url": "https://developer.mozilla.org/en-US/docs/Learn_web_development",
                "metadata": {"provider": "MDN", "placeholder": False},
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"{'Updated' if not created else 'Created'} "
                "Introduction to Web Development."
            )
        )

    def lesson_content(self, lesson_title):
        """Create realistic structured content blocks for one demonstration lesson."""

        return [
            {
                "type": "heading",
                "level": 2,
                "text": lesson_title,
            },
            {
                "type": "paragraph",
                "text": (
                    "This lesson introduces the central idea in a practical way. "
                    "Read the explanation, examine the example, and connect the "
                    "concept to a real web page."
                ),
            },
            {
                "type": "code",
                "language": "html",
                "code": (
                    '<main class="container">\n'
                    '  <h1>My learning project</h1>\n'
                    '  <p>Structured content is easier to understand.</p>\n'
                    "</main>"
                ),
            },
            {
                "type": "paragraph",
                "text": (
                    "Try modifying the example and inspect how its structure "
                    "affects the final browser interface."
                ),
            },
        ]
