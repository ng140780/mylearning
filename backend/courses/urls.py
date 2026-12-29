from rest_framework import routers

from .views import (
    CourseSectionViewSet,
    CourseTopicViewSet,
    CourseViewSet,
    LearningResourceViewSet,
    LessonViewSet,
)

router = routers.DefaultRouter()
router.register("sections", CourseSectionViewSet, basename="course-section")
router.register("topics", CourseTopicViewSet, basename="course-topic")
router.register("lessons", LessonViewSet, basename="lesson")
router.register("resources", LearningResourceViewSet, basename="learning-resource")
router.register("", CourseViewSet, basename="course")

urlpatterns = router.urls
