"""Data-access layer for journals, skills and tags."""

from datetime import date

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.journal import Journal, Skill, Tag


class JournalRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _with_relations(self, stmt: Select) -> Select:
        return stmt.options(
            selectinload(Journal.summary),
            selectinload(Journal.skills),
            selectinload(Journal.tags),
        )

    def get(self, journal_id: int, user_id: int) -> Journal | None:
        stmt = self._with_relations(
            select(Journal).where(Journal.id == journal_id, Journal.user_id == user_id)
        )
        return self.db.scalar(stmt)

    def _filtered(
        self,
        user_id: int,
        *,
        search: str | None,
        category: str | None,
        skill: str | None,
        tag: str | None,
        date_from: date | None,
        date_to: date | None,
    ) -> Select:
        stmt = select(Journal).where(Journal.user_id == user_id)
        if search:
            like = f"%{search}%"
            stmt = stmt.where(or_(Journal.title.ilike(like), Journal.content.ilike(like)))
        if category:
            stmt = stmt.where(Journal.category == category)
        if date_from:
            stmt = stmt.where(Journal.date >= date_from)
        if date_to:
            stmt = stmt.where(Journal.date <= date_to)
        if skill:
            stmt = stmt.where(Journal.skills.any(Skill.name == skill))
        if tag:
            stmt = stmt.where(Journal.tags.any(Tag.name == tag))
        return stmt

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
        base = self._filtered(
            user_id,
            search=search,
            category=category,
            skill=skill,
            tag=tag,
            date_from=date_from,
            date_to=date_to,
        )
        total = self.db.scalar(select(func.count()).select_from(base.subquery())) or 0
        stmt = (
            self._with_relations(base)
            .order_by(Journal.date.desc(), Journal.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list(self.db.scalars(stmt).all())
        return items, total

    def add(self, journal: Journal) -> Journal:
        self.db.add(journal)
        self.db.commit()
        return self.get(journal.id, journal.user_id)  # type: ignore[return-value]

    def save(self, journal: Journal) -> Journal:
        self.db.add(journal)
        self.db.commit()
        return self.get(journal.id, journal.user_id)  # type: ignore[return-value]

    def delete(self, journal: Journal) -> None:
        self.db.delete(journal)
        self.db.commit()

    def get_or_create_skill(self, name: str) -> Skill:
        skill = self.db.scalar(select(Skill).where(Skill.name == name))
        if skill is None:
            skill = Skill(name=name)
            self.db.add(skill)
            self.db.flush()
        return skill

    def get_or_create_tag(self, name: str) -> Tag:
        tag = self.db.scalar(select(Tag).where(Tag.name == name))
        if tag is None:
            tag = Tag(name=name)
            self.db.add(tag)
            self.db.flush()
        return tag
