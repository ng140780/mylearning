import json
from urllib import error, request

from django.conf import settings


class AIProviderError(Exception):
    """Safe provider error that never includes credentials or provider secrets."""


class AIAdapter:
    def generate(self, prompt, context=None):
        raise NotImplementedError


class DisabledProvider(AIAdapter):
    def generate(self, prompt, context=None):
        raise AIProviderError(
            "AI provider is disabled. Configure AI_PROVIDER and AI API settings."
        )


class MockProvider(AIAdapter):
    """Deterministic provider for tests and local development demonstrations."""

    def generate(self, prompt, context=None):
        purpose = (context or {}).get("purpose", "content")
        return {
            "title": "Generated draft",
            "purpose": purpose,
            "content": [
                {
                    "type": "paragraph",
                    "text": f"This is a mocked {purpose} draft.",
                }
            ],
            "questions": [],
        }


class OpenAICompatibleProvider(AIAdapter):
    """Adapter for OpenAI-style /chat/completions compatible local or hosted APIs."""

    def generate(self, prompt, context=None):
        base_url = settings.AI_API_BASE_URL.rstrip("/")
        if not base_url:
            raise AIProviderError(
                "AI_API_BASE_URL is required for the openai-compatible provider."
            )
        headers = {"Content-Type": "application/json"}
        if settings.AI_API_KEY:
            headers["Authorization"] = f"Bearer {settings.AI_API_KEY}"
        payload = {
            "model": settings.AI_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "Return valid JSON. Do not include API keys or secrets.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.3,
        }
        body = json.dumps(payload).encode("utf-8")
        endpoint = f"{base_url}/chat/completions"
        http_request = request.Request(
            endpoint,
            data=body,
            headers=headers,
            method="POST",
        )
        try:
            with request.urlopen(
                http_request,
                timeout=settings.AI_REQUEST_TIMEOUT_SECONDS,
            ) as response:
                payload_response = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exception:
            if exception.code == 429:
                raise AIProviderError(
                    "The AI provider is currently rate limited."
                ) from exception
            raise AIProviderError(
                f"The AI provider returned HTTP {exception.code}."
            ) from exception
        except (error.URLError, TimeoutError):
            raise AIProviderError(
                "The AI provider is unavailable or the request timed out."
            )
        except json.JSONDecodeError as exception:
            raise AIProviderError(
                "The AI provider returned invalid JSON."
            ) from exception

        try:
            text = payload_response["choices"][0]["message"]["content"]
            return json.loads(text)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exception:
            raise AIProviderError(
                "The AI provider returned an invalid response."
            ) from exception


def get_ai_adapter():
    provider = settings.AI_PROVIDER.lower()
    adapters = {
        "disabled": DisabledProvider,
        "mock": MockProvider,
        "openai-compatible": OpenAICompatibleProvider,
    }
    adapter_class = adapters.get(provider)
    if adapter_class is None:
        raise AIProviderError(
            f"The configured AI provider '{provider}' is not supported."
        )
    return adapter_class()
