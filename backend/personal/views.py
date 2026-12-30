import json
from datetime import timedelta

from django.db.models import Avg, Q
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.contenttypes.models import ContentType

from activities.models import (
    ActivitySubmission,
    LearningActivity,
    ProgressRecord,
    QuizAttempt,
)
from courses.models import Course, LearningResource, Lesson
from pathways.models import LearningPathway
from programmes.models import AcademicProgramme
from .models import Bookmark, LearningScheduleItem, LessonNote
from .serializers import (
    BookmarkSerializer,
    LearningScheduleItemSerializer,
    LessonNoteSerializer,
)


class LearnerViewSetMixin:
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(learner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(learner=self.request.user)


class LessonNoteViewSet(LearnerViewSetMixin, viewsets.ModelViewSet):
    serializer_class = LessonNoteSerializer
    queryset = LessonNote.objects.select_related("lesson")

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(body__icontains=search)
            )
        return queryset


class BookmarkViewSet(LearnerViewSetMixin, viewsets.ModelViewSet):
    serializer_class = BookmarkSerializer
    queryset = Bookmark.objects.select_related("content_type")


class LearningScheduleItemViewSet(
    LearnerViewSetMixin, viewsets.ModelViewSet
):
    serializer_class = LearningScheduleItemSerializer
    queryset = LearningScheduleItem.objects.select_related("content_type")

    def get_queryset(self):
        queryset = super().get_queryset()
        status_filter = self.request.query_params.get("status")
        overdue = self.request.query_params.get("overdue")
        today = timezone.localdate()
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if overdue == "true":
            queryset = queryset.exclude(
                status__in=[
                    LearningScheduleItem.Status.COMPLETED,
                    LearningScheduleItem.Status.CANCELLED,
                ]
            ).filter(target_date__lt=today)
        return queryset


class GlobalSearchView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        result_type = request.query_params.get("type", "").strip()
        if not query:
            return Response({"count": 0, "results": []})

        results = []

        def add(queryset, result_type_name, title, description, href):
            if result_type and result_type != result_type_name:
                return
            for item in queryset[:20]:
                results.append(
                    {
                        "type": result_type_name,
                        "title": title(item),
                        "description": description(item),
                        "href": href(item),
                    }
                )

        add(
            Course.objects.filter(
                publication_status=Course.PublicationStatus.PUBLISHED
            ).filter(Q(title__icontains=query) | Q(description__icontains=query)),
            "course",
            lambda item: item.title,
            lambda item: item.short_description,
            lambda item: f"/courses/{item.slug}",
        )
        add(
            Lesson.objects.filter(
                publication_status=Lesson.PublicationStatus.PUBLISHED,
                topic__section__course__publication_status=Course.PublicationStatus.PUBLISHED,
            ).filter(Q(title__icontains=query) | Q(description__icontains=query)),
            "lesson",
            lambda item: item.title,
            lambda item: item.description,
            lambda item: f"/lessons/{item.id}",
        )
        add(
            LearningPathway.objects.filter(
                publication_status=LearningPathway.PublicationStatus.PUBLISHED
            ).filter(Q(title__icontains=query) | Q(description__icontains=query)),
            "pathway",
            lambda item: item.title,
            lambda item: item.description,
            lambda item: f"/pathways/{item.slug}",
        )
        add(
            AcademicProgramme.objects.filter(
                publication_status=AcademicProgramme.PublicationStatus.PUBLISHED
            ).filter(Q(title__icontains=query) | Q(description__icontains=query)),
            "programme",
            lambda item: item.title,
            lambda item: item.description,
            lambda item: f"/programmes/{item.slug}",
        )
        add(
            LearningResource.objects.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(category__icontains=query)
                | Q(tags__icontains=query)
            ),
            "resource",
            lambda item: item.title,
            lambda item: item.description,
            lambda item: item.external_url or "/resources",
        )
        add(
            LearningActivity.objects.filter(
                publication_status=LearningActivity.PublicationStatus.PUBLISHED
            ).filter(Q(title__icontains=query) | Q(description__icontains=query)),
            "activity",
            lambda item: item.title,
            lambda item: item.description,
            lambda item: (
                f"/quizzes/{item.slug}"
                if item.activity_type == "quiz"
                else f"/assignments/{item.slug}"
                if item.activity_type in {"assignment", "project"}
                else f"/assessments/{item.id}"
            ),
        )
        if request.user.is_authenticated:
            add(
                LessonNote.objects.filter(learner=request.user).filter(
                    Q(title__icontains=query) | Q(body__icontains=query)
                ),
                "note",
                lambda item: item.title or item.lesson.title,
                lambda item: item.body,
                lambda item: f"/lessons/{item.lesson_id}",
            )
        return Response({"count": len(results), "results": results[:100]})


class LearnerAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        learner = request.user
        progress = ProgressRecord.objects.filter(learner=learner)
        quiz_attempts = QuizAttempt.objects.filter(
            learner=learner,
            status=QuizAttempt.Status.SUBMITTED,
        )
        submissions = ActivitySubmission.objects.filter(learner=learner)
        now = timezone.now()
        history = progress.filter(updated_at__gte=now - timedelta(days=30)).order_by(
            "updated_at"
        )

        course_progress = progress.filter(
            content_type=ContentType.objects.get_for_model(Course)
        )
        pathway_progress = progress.filter(
            content_type=ContentType.objects.get_for_model(LearningPathway)
        )
        programme_progress = progress.filter(
            content_type=ContentType.objects.get_for_model(AcademicProgramme)
        )
        quiz_score = quiz_attempts.aggregate(
            average=Avg("score"),
            maximum=Avg("maximum_marks"),
        )
        submitted_assignments = submissions.exclude(
            status=ActivitySubmission.Status.DRAFT
        )
        time_spent_seconds = sum(
            progress.values_list("time_spent_seconds", flat=True)
        )
        return Response(
            {
                "time": {
                    "time_spent_seconds": time_spent_seconds,
                    "data_available": progress.exists(),
                },
                "completion": {
                    "courses_completed": course_progress.filter(
                        status=ProgressRecord.Status.COMPLETED
                    ).count(),
                    "courses_tracked": course_progress.count(),
                    "pathways_completed": pathway_progress.filter(
                        status=ProgressRecord.Status.COMPLETED
                    ).count(),
                    "pathways_tracked": pathway_progress.count(),
                    "programmes_completed": programme_progress.filter(
                        status=ProgressRecord.Status.COMPLETED
                    ).count(),
                    "programmes_tracked": programme_progress.count(),
                },
                "quiz_performance": {
                    "attempts": quiz_attempts.count(),
                    "average_score": quiz_score["average"],
                    "average_maximum_marks": quiz_score["maximum"],
                    "passed": quiz_attempts.filter(passed=True).count(),
                    "data_available": quiz_attempts.exists(),
                },
                "assignment_results": {
                    "submissions": submitted_assignments.count(),
                    "graded": submitted_assignments.exclude(score__isnull=True).count(),
                    "data_available": submitted_assignments.exists(),
                },
                "consistency": {
                    "active_days_30": history.dates("updated_at", "day").count(),
                    "recent_updates": history.count(),
                    "data_available": history.exists(),
                },
                "progress_over_time": [
                    {
                        "date": day,
                        "updates": progress.filter(updated_at__date=day).count(),
                    }
                    for day in history.dates("updated_at", "day")
                ],
                "recent_activity": [
                    {
                        "id": item.id,
                        "status": item.status,
                        "completion_percent": item.completion_percent,
                        "updated_at": item.updated_at,
                    }
                    for item in progress.order_by("-updated_at")[:10]
                ],
            }
        )


class PersonalDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        learner = request.user
        progress = ProgressRecord.objects.filter(learner=learner)
        courses = progress.filter(
            content_type=ContentType.objects.get_for_model(Course),
            status__in=[
                ProgressRecord.Status.IN_PROGRESS,
                ProgressRecord.Status.COMPLETED,
            ],
        ).select_related("content_type").order_by("-updated_at")[:6]
        pathways = progress.filter(
            content_type=ContentType.objects.get_for_model(LearningPathway)
        ).select_related("content_type").order_by("-updated_at")[:6]
        programmes = progress.filter(
            content_type=ContentType.objects.get_for_model(AcademicProgramme)
        ).select_related("content_type").order_by("-updated_at")[:6]

        today = timezone.localdate()
        schedule = LearningScheduleItem.objects.filter(
            learner=learner
        ).exclude(
            status__in=[
                LearningScheduleItem.Status.COMPLETED,
                LearningScheduleItem.Status.CANCELLED,
            ]
        ).filter(target_date__gte=today).order_by("target_date")[:10]
        overdue_count = LearningScheduleItem.objects.filter(
            learner=learner
        ).exclude(
            status__in=[
                LearningScheduleItem.Status.COMPLETED,
                LearningScheduleItem.Status.CANCELLED,
            ]
        ).filter(target_date__lt=today).count()

        unfinished = LearningActivity.objects.filter(
            publication_status=LearningActivity.PublicationStatus.PUBLISHED
        ).filter(
            Q(available_until__isnull=True)
            | Q(available_until__gte=timezone.now())
        )[:10]

        def progress_item(item):
            target = item.target
            href = f"/courses/{target.slug}" if isinstance(target, Course) else None
            return {
                "id": item.id,
                "title": str(target) if target else "Unavailable",
                "status": item.status,
                "completion_percent": item.completion_percent,
                "href": href,
            }

        return Response(
            {
                "courses": [progress_item(item) for item in courses],
                "pathways": [progress_item(item) for item in pathways],
                "programmes": [progress_item(item) for item in programmes],
                "upcoming": [
                    {
                        "id": item.id,
                        "title": item.title,
                        "target_date": item.target_date,
                        "status": item.status,
                        "overdue": False,
                    }
                    for item in schedule
                ],
                "overdue_count": overdue_count,
                "unfinished_activities": [
                    {
                        "id": item.id,
                        "title": item.title,
                        "activity_type": item.activity_type,
                        "due_at": item.due_at,
                        "slug": item.slug,
                    }
                    for item in unfinished
                ],
                "recent_activity": [
                    {
                        "id": item.id,
                        "title": str(item.target) if item.target else "Unavailable",
                        "status": item.status,
                        "completion_percent": item.completion_percent,
                        "updated_at": item.updated_at,
                    }
                    for item in progress.order_by("-updated_at")[:10]
                ],
            }
        )


class PersonalDataExportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        learner = request.user
        export = {
            "exported_at": timezone.now(),
            "learner": {
                "id": learner.id,
                "username": learner.username,
                "email": learner.email,
            },
            "notes": [
                {
                    "id": item.id,
                    "lesson_id": item.lesson_id,
                    "title": item.title,
                    "body": item.body,
                    "created_at": item.created_at,
                    "updated_at": item.updated_at,
                }
                for item in LessonNote.objects.filter(learner=learner)
            ],
            "bookmarks": [
                {
                    "id": item.id,
                    "target_type": item.content_type.model,
                    "target_id": item.object_id,
                    "created_at": item.created_at,
                }
                for item in Bookmark.objects.filter(learner=learner).select_related(
                    "content_type"
                )
            ],
            "learning_schedule": [
                {
                    "id": item.id,
                    "title": item.title,
                    "notes": item.notes,
                    "target_date": item.target_date,
                    "planned_minutes": item.planned_minutes,
                    "actual_minutes": item.actual_minutes,
                    "status": item.status,
                    "target_type": (
                        item.content_type.model if item.content_type else None
                    ),
                    "target_id": item.object_id,
                }
                for item in LearningScheduleItem.objects.filter(
                    learner=learner
                ).select_related("content_type")
            ],
            "progress": [
                {
                    "target_type": item.content_type.model,
                    "target_id": item.object_id,
                    "status": item.status,
                    "completion_percent": str(item.completion_percent),
                    "time_spent_seconds": item.time_spent_seconds,
                    "updated_at": item.updated_at,
                }
                for item in ProgressRecord.objects.filter(
                    learner=learner
                ).select_related("content_type")
            ],
        }
        response = HttpResponse(
            json.dumps(export, default=str, indent=2),
            content_type="application/json",
        )
        response["Content-Disposition"] = (
            'attachment; filename="mylearning-personal-data.json"'
        )
        return response
