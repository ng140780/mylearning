import { getJson, requestJson } from "./apiClient";

export interface AIGenerationRequest {
  id: number;
  purpose: string;
  status: string;
  instructions: string;
  context: Record<string, unknown>;
  provider_name: string;
  model_name: string;
  provider_metadata: Record<string, unknown>;
  error_message: string;
  created_at: string;
}

export interface AIGeneratedDraft {
  id: number;
  title: string;
  content: Record<string, unknown>;
  edited_content: Record<string, unknown>;
  status: string;
  validation_issues: string[];
  import_target: string;
  import_id: number | null;
  created_at: string;
}

export interface AIConversation {
  id: number;
  lesson: number | null;
  title: string;
  provider_name: string;
  model_name: string;
  messages: Array<{
    id: number;
    role: "user" | "assistant";
    content: string;
    grounding: Record<string, unknown>;
    provider_metadata: Record<string, unknown>;
  }>;
}

export function getAIStatus() {
  return getJson<{
    provider: string;
    model: string | null;
    api_base_configured: boolean;
    api_key_configured: boolean;
    timeout_seconds: number;
  }>("/api/ai/status/");
}

export function generateAIContent(values: {
  purpose: string;
  instructions: string;
  context: Record<string, unknown>;
}) {
  return requestJson<AIGenerationRequest>(
    "/api/ai/requests/generate/",
    "POST",
    values,
  );
}

export function getAIDrafts() {
  return getJson<{ count: number; results: AIGeneratedDraft[] }>("/api/ai/drafts/");
}

export function updateAIDraft(id: number, editedContent: Record<string, unknown>) {
  return requestJson<AIGeneratedDraft>(
    `/api/ai/drafts/${id}/`,
    "PATCH",
    { edited_content: editedContent },
  );
}

export function previewAIDraft(id: number) {
  return requestJson<{ draft: AIGeneratedDraft; valid: boolean; issues: string[] }>(
    `/api/ai/drafts/${id}/preview/`,
    "POST",
  );
}

export function approveAIDraft(id: number) {
  return requestJson<AIGeneratedDraft>(
    `/api/ai/drafts/${id}/approve/`,
    "POST",
  );
}

export function rejectAIDraft(id: number) {
  return requestJson<AIGeneratedDraft>(
    `/api/ai/drafts/${id}/reject/`,
    "POST",
  );
}

export function importAIDraft(
  id: number,
  targetType: "course" | "lesson" | "activity" | "resource",
  targetId?: number,
) {
  return requestJson<AIGeneratedDraft>(
    `/api/ai/drafts/${id}/import_content/`,
    "POST",
    { target_type: targetType, target_id: targetId },
  );
}

export function getAIConversations() {
  return getJson<{ count: number; results: AIConversation[] }>(
    "/api/ai/conversations/",
  );
}

export function createAIConversation(lessonId: number | null, title: string) {
  return requestJson<AIConversation>(
    "/api/ai/conversations/",
    "POST",
    { lesson: lessonId, title },
  );
}

export function sendAIMessage(conversationId: number, message: string) {
  return requestJson<{
    message: AIConversation["messages"][number];
    assistant_available: boolean;
  }>(
    `/api/ai/conversations/${conversationId}/message/`,
    "POST",
    { message },
  );
}
