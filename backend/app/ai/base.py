"""Abstract interface for the AI layer.

Phase 1 ships a deterministic stub implementation. Later phases provide
Ollama / OpenAI backed implementations that satisfy the same interface, so
the rest of the application never needs to change.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class SummaryResult:
    short_summary: str
    professional_summary: str
    skills: list[str] = field(default_factory=list)


class AIService(ABC):
    """Provider-agnostic AI operations used across the application."""

    name: str = "base"

    @abstractmethod
    def generate_summary(self, title: str, content: str) -> SummaryResult:
        """Produce a short summary, professional summary and detected skills."""

    @abstractmethod
    def generate_tags(self, title: str, content: str) -> list[str]:
        """Produce smart tags for a journal entry."""

    @abstractmethod
    def generate_report(self, report_type: str, entries: list[str]) -> str:
        """Produce a weekly/monthly narrative report from journal texts."""

    @abstractmethod
    def answer_question(self, question: str, context: list[str]) -> str:
        """Answer a question using retrieved journal context (RAG)."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Return an embedding vector for the given text."""
