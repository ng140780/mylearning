from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import LessonProgressView, ProgressRecordViewSet, ProgressSummaryView

router = DefaultRouter()
router.register("", ProgressRecordViewSet, basename="progress-record")

urlpatterns = [
    path("summary/", ProgressSummaryView.as_view(), name="progress-summary"),
    path(
        "lessons/<int:lesson_id>/",
        LessonProgressView.as_view(),
        name="lesson-progress",
    ),
    path("", include(router.urls)),
]
