"""Service layer for journal entries and AI enrichment."""

from datetime import date

from sqlalchemy.orm import Session

from app.ai.base import AIService
from app.core.exceptions import NotFoundError
from app.models.journal import Embedding, Journal, Summary
from app.repositories.journal_repository import JournalRepository
from app.schemas.journal import JournalCreate, JournalUpdate


class JournalService:
    def __init__(self, db: Session, ai: AIService) -> None:
        self.db = db
        self.repo = JournalRepository(db)
        self.ai = ai

    def _enrich(self, journal: Journal, extra_tags: list[str] | None = None) -> None:
        """Attach AI-generated summary, skills, tags and embedding."""
        result = self.ai.generate_summary(journal.title, journal.content)

        if journal.summary is None:
            journal.summary = Summary(
                short_summary=result.short_summary,
                professional_summary=result.professional_summary,
            )
        else:
            journal.summary.short_summary = result.short_summary
            journal.summary.professional_summary = result.professional_summary

        journal.skills = [self.repo.get_or_create_skill(name) for name in result.skills]

        tag_names = list(dict.fromkeys((extra_tags or []) + self.ai.generate_tags(
            journal.title, journal.content
        )))
        journal.tags = [self.repo.get_or_create_tag(name) for name in tag_names]

    def create(self, user_id: int, data: JournalCreate) -> Journal:
        journal = Journal(
            user_id=user_id,
            title=data.title,
            content=data.content,
            date=data.date,
            hours=data.hours,
            category=data.category.value,
        )
        self.db.add(journal)
        self._enrich(journal, extra_tags=data.tags)
        self.db.flush()

        vector = self.ai.embed(f"{journal.title}\n{journal.content}")
        self.db.add(Embedding(journal_id=journal.id, embedding_vector=vector, dim=len(vector)))

        return self.repo.save(journal)

    def get(self, journal_id: int, user_id: int) -> Journal:
        journal = self.repo.get(journal_id, user_id)
        if not journal:
            raise NotFoundError("Journal entry not found.")
        return journal

    def list(
        self,
        user_id: int,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        category: str | None = None,
        skill: str | None = None,
        tag: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> tuple[list[Journal], int]:
        return self.repo.list(
            user_id,
            page=page,
            page_size=page_size,
            search=search,
            category=category,
            skill=skill,
            tag=tag,
            date_from=date_from,
            date_to=date_to,
        )

    def update(self, journal_id: int, user_id: int, data: JournalUpdate) -> Journal:
        journal = self.get(journal_id, user_id)
        payload = data.model_dump(exclude_unset=True)
        explicit_tags = payload.pop("tags", None)
        content_changed = False
        for field, value in payload.items():
            if field == "category" and value is not None:
                value = value.value if hasattr(value, "value") else value
            if field in {"title", "content"}:
                content_changed = True
            setattr(journal, field, value)

        if content_changed or explicit_tags is not None:
            self._enrich(journal, extra_tags=explicit_tags)
        return self.repo.save(journal)

    def delete(self, journal_id: int, user_id: int) -> None:
        journal = self.get(journal_id, user_id)
        self.repo.delete(journal)
