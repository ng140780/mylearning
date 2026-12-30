from rest_framework import serializers

from .models import (
    AIConversation,
    AIConversationMessage,
    AIGeneratedDraft,
    AIGenerationRequest,
    PromptTemplate,
)


class PromptTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromptTemplate
        fields = [
            "id",
            "name",
            "key",
            "purpose",
            "system_prompt",
            "user_prompt_template",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class AIGenerationRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIGenerationRequest
        fields = [
            "id",
            "purpose",
            "status",
            "instructions",
            "context",
            "provider_name",
            "model_name",
            "provider_metadata",
            "error_message",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "provider_name",
            "model_name",
            "provider_metadata",
            "error_message",
            "created_at",
            "updated_at",
        ]

    def validate_purpose(self, value):
        if value not in dict(AIGenerationRequest.Purpose.choices):
            raise serializers.ValidationError("Unsupported generation purpose.")
        return value

    def validate_context(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Context must be an object.")
        for key in ("course_id", "pathway_id", "programme_id", "lesson_id"):
            if key in value:
                if type(value[key]) is not int or value[key] < 1:
                    raise serializers.ValidationError(
                        {key: "Context IDs must be positive integers."}
                    )
        return value


class AIGeneratedDraftSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIGeneratedDraft
        fields = [
            "id",
            "request",
            "title",
            "content",
            "edited_content",
            "status",
            "validation_issues",
            "import_target",
            "import_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "request",
            "content",
            "status",
            "validation_issues",
            "import_target",
            "import_id",
            "created_at",
            "updated_at",
        ]

    def validate_edited_content(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Edited content must be an object.")
        return value


class AIConversationMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIConversationMessage
        fields = [
            "id",
            "role",
            "content",
            "grounding",
            "provider_metadata",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "role",
            "grounding",
            "provider_metadata",
            "created_at",
        ]


class AIConversationSerializer(serializers.ModelSerializer):
    messages = AIConversationMessageSerializer(many=True, read_only=True)

    class Meta:
        model = AIConversation
        fields = [
            "id",
            "lesson",
            "title",
            "provider_name",
            "model_name",
            "messages",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "provider_name",
            "model_name",
            "created_at",
            "updated_at",
        ]
