from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from activities.models import LearningActivity
from courses.models import Course, LearningResource, Lesson
from pathways.models import LearningPathway
from programmes.models import AcademicProgramme


class AdministrationDashboardView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        courses = Course.objects.all()
        pathways = LearningPathway.objects.all()
        programmes = AcademicProgramme.objects.all()
        lessons = Lesson.objects.all()
        activities = LearningActivity.objects.all()
        resources = LearningResource.objects.all()

        course_attention = []
        for course in courses.prefetch_related("sections__topics__lessons"):
            if course.publication_status != Course.PublicationStatus.PUBLISHED:
                continue
            issues = []
            if not course.description.strip():
                issues.append("Missing description")
            if not course.learning_objectives:
                issues.append("Missing learning objectives")
            if not course.sections.exists():
                issues.append("No sections")
            if course.sections.filter(topics__isnull=True).exists():
                issues.append("Section missing topics")
            if issues:
                course_attention.append(
                    {"id": course.id, "title": course.title, "issues": issues}
                )

        lesson_attention = [
            {"id": lesson.id, "title": lesson.title, "issues": ["Missing lesson content"]}
            for lesson in lessons.filter(
                publication_status=Lesson.PublicationStatus.PUBLISHED
            ).filter(Q(content=[]))
        ]

        quiz_attention = []
        for quiz in activities.filter(
            activity_type=LearningActivity.ActivityType.QUIZ,
        ).select_related("quiz_configuration").prefetch_related(
            "quiz_configuration__questions"
        ):
            if not hasattr(quiz, "quiz_configuration"):
                quiz_attention.append(
                    {"id": quiz.id, "title": quiz.title, "issues": ["Missing quiz configuration"]}
                )
                continue
            if not quiz.quiz_configuration.questions.exists():
                quiz_attention.append(
                    {"id": quiz.id, "title": quiz.title, "issues": ["No quiz questions"]}
                )

        recent = []
        for model, title_field in [
            (Course, "title"),
            (LearningPathway, "title"),
            (AcademicProgramme, "title"),
            (LearningActivity, "title"),
        ]:
            for item in model.objects.order_by("-updated_at")[:3]:
                recent.append(
                    {
                        "id": item.id,
                        "title": getattr(item, title_field),
                        "type": model._meta.verbose_name.title(),
                        "updated_at": item.updated_at,
                    }
                )
        recent.sort(key=lambda item: item["updated_at"], reverse=True)

        return Response(
            {
                "totals": {
                    "courses": courses.count(),
                    "lessons": lessons.count(),
                    "resources": resources.count(),
                    "pathways": pathways.count(),
                    "programmes": programmes.count(),
                    "activities": activities.count(),
                },
                "publication": {
                    "draft": (
                        courses.filter(publication_status="draft").count()
                        + pathways.filter(publication_status="draft").count()
                        + programmes.filter(publication_status="draft").count()
                        + activities.filter(publication_status="draft").count()
                    ),
                    "published": (
                        courses.filter(publication_status="published").count()
                        + pathways.filter(publication_status="published").count()
                        + programmes.filter(publication_status="published").count()
                        + activities.filter(publication_status="published").count()
                    ),
                    "archived": (
                        courses.filter(publication_status="archived").count()
                        + pathways.filter(publication_status="archived").count()
                        + programmes.filter(publication_status="archived").count()
                        + activities.filter(publication_status="archived").count()
                    ),
                },
                "recent": recent[:10],
                "attention": {
                    "courses": course_attention,
                    "lessons": lesson_attention,
                    "quizzes": quiz_attention,
                },
            }
        )
