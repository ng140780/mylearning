from django.contrib import admin

from .models import (
    AIConversation,
    AIConversationMessage,
    AIGeneratedDraft,
    AIGenerationRequest,
    PromptTemplate,
)


admin.site.register(PromptTemplate)
admin.site.register(AIGenerationRequest)
admin.site.register(AIGeneratedDraft)
admin.site.register(AIConversation)
admin.site.register(AIConversationMessage)
