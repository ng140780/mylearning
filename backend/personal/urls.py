from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    BookmarkViewSet,
    GlobalSearchView,
    LearnerAnalyticsView,
    LearningScheduleItemViewSet,
    LessonNoteViewSet,
    PersonalDashboardView,
    PersonalDataExportView,
)


router = DefaultRouter()
router.register("notes", LessonNoteViewSet, basename="lesson-note")
router.register("bookmarks", BookmarkViewSet, basename="bookmark")
router.register("schedule", LearningScheduleItemViewSet, basename="schedule")

urlpatterns = [
    path("search/", GlobalSearchView.as_view(), name="personal-search"),
    path("analytics/", LearnerAnalyticsView.as_view(), name="personal-analytics"),
    path("dashboard/", PersonalDashboardView.as_view(), name="personal-dashboard"),
    path("export/", PersonalDataExportView.as_view(), name="personal-export"),
]
urlpatterns += router.urls
