from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    AIGeneratedDraftViewSet,
    AIGenerationRequestViewSet,
    AIConversationViewSet,
    PromptTemplateViewSet,
    AIProviderStatusView,
)


router = DefaultRouter()
router.register("templates", PromptTemplateViewSet, basename="ai-template")
router.register("requests", AIGenerationRequestViewSet, basename="ai-request")
router.register("drafts", AIGeneratedDraftViewSet, basename="ai-draft")
router.register("conversations", AIConversationViewSet, basename="ai-conversation")

urlpatterns = [
    path("status/", AIProviderStatusView.as_view(), name="ai-provider-status"),
] + router.urls
