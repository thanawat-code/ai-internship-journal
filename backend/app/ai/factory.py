"""Factory that selects the configured AI provider."""

from functools import lru_cache

from app.ai.base import AIService
from app.ai.stub import StubAIService
from app.core.config import settings


@lru_cache
def get_ai_service() -> AIService:
    provider = settings.AI_PROVIDER.lower()
    if provider == "stub":
        return StubAIService()
    # Ollama and OpenAI providers are introduced in later phases. Until then we
    # fall back to the deterministic stub so the app always works.
    return StubAIService()
