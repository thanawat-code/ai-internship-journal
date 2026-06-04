"""AI layer (provider-agnostic interface + implementations)."""

from app.ai.base import AIService, SummaryResult
from app.ai.factory import get_ai_service

__all__ = ["AIService", "SummaryResult", "get_ai_service"]
