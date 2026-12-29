from rest_framework.routers import DefaultRouter

from .views import LearningPathwayViewSet, PathwayStageViewSet

router = DefaultRouter()
router.register("stages", PathwayStageViewSet, basename="pathway-stage")
router.register("", LearningPathwayViewSet, basename="pathway")

urlpatterns = router.urls
