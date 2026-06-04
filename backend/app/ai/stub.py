"""Deterministic stub AI provider used in Phase 1.

It produces sensible, reproducible output without any external dependency so
the full application is runnable and testable end-to-end. Replace with the
Ollama/OpenAI providers in later phases.
"""

from __future__ import annotations

import hashlib
import re

from app.ai.base import AIService, SummaryResult
from app.ai.keywords import extract_skills

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _first_sentence(content: str) -> str:
    content = content.strip()
    if not content:
        return ""
    parts = _SENTENCE_SPLIT.split(content)
    return parts[0].strip()


class StubAIService(AIService):
    name = "stub"

    def generate_summary(self, title: str, content: str) -> SummaryResult:
        first = _first_sentence(content) or title
        short = first if first.endswith((".", "!", "?")) else f"{first}."
        professional = (
            f"Worked on '{title.strip()}'. {short} "
            "This activity contributed to the intern's overall project progress."
        ).strip()
        skills = extract_skills(f"{title}\n{content}")
        return SummaryResult(
            short_summary=short,
            professional_summary=professional,
            skills=skills,
        )

    def generate_tags(self, title: str, content: str) -> list[str]:
        return extract_skills(f"{title}\n{content}", limit=6)

    def generate_report(self, report_type: str, entries: list[str]) -> str:
        count = len(entries)
        header = f"{report_type.capitalize()} Report"
        if not entries:
            return f"{header}\n\nNo journal entries were found for this period."
        bullets = "\n".join(f"- {_first_sentence(e) or e[:80]}" for e in entries)
        return (
            f"{header}\n\n"
            f"Activities Completed ({count}):\n{bullets}\n\n"
            "Lessons Learned:\nContinued building hands-on experience across the "
            "tasks listed above.\n\n"
            "Recommendations:\nKeep documenting daily work to track skill growth."
        )

    def answer_question(self, question: str, context: list[str]) -> str:
        if not context:
            return (
                "I couldn't find any relevant journal entries to answer that yet. "
                "Try adding more entries."
            )
        joined = " ".join(context[:3])
        snippet = joined[:300]
        return (
            f"Based on your journals: {snippet}"
            f"{'...' if len(joined) > 300 else ''}"
        )

    def embed(self, text: str) -> list[float]:
        # Deterministic pseudo-embedding derived from a hash; dimensionality 16.
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return [b / 255.0 for b in digest[:16]]
