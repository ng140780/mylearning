from rest_framework.routers import DefaultRouter

from .views import (
    AcademicProgrammeViewSet,
    CourseCatalogueViewSet,
    ProgrammeNodeViewSet,
)

router = DefaultRouter()
router.register("courses", CourseCatalogueViewSet, basename="assignment-course")
router.register("nodes", ProgrammeNodeViewSet, basename="programme-node")
router.register("", AcademicProgrammeViewSet, basename="programme")

urlpatterns = router.urls
