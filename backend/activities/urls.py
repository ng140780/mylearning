from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    ActivityTimeProgressView,
    AssessmentComponentCreateView,
    AssessmentComponentDetailView,
    AssessmentViewSet,
    AssignmentViewSet,
    GradeSubmissionView,
    LearningActivityViewSet,
    QuizAttemptSubmitView,
    QuizViewSet,
    SubmissionFileDownloadView,
)

router = DefaultRouter()
router.register("quizzes", QuizViewSet, basename="quiz")
router.register("assignments", AssignmentViewSet, basename="assignment")
router.register("assessments", AssessmentViewSet, basename="assessment")
router.register("", LearningActivityViewSet, basename="learning-activity")

urlpatterns = router.urls
urlpatterns += [
    path(
        "quiz-attempts/<int:attempt_id>/submit/",
        QuizAttemptSubmitView.as_view(),
        name="quiz-attempt-submit",
    ),
    path(
        "submission/<int:submission_id>/grade/",
        GradeSubmissionView.as_view(),
        name="activity-submission-grade",
    ),
    path(
        "submission-files/<int:file_id>/",
        SubmissionFileDownloadView.as_view(),
        name="activity-submission-file-download",
    ),
    path(
        "assessments/<int:assessment_id>/components/",
        AssessmentComponentCreateView.as_view(),
        name="assessment-component-create",
    ),
    path(
        "assessment-components/<int:component_id>/",
        AssessmentComponentDetailView.as_view(),
        name="assessment-component-detail",
    ),
    path(
        "<int:activity_id>/time/",
        ActivityTimeProgressView.as_view(),
        name="activity-time-progress",
    ),
]
