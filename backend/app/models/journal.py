"""Journal, summary, skill and tag models."""

from datetime import date

from sqlalchemy import (
    JSON,
    Column,
    Date,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

journal_skills = Table(
    "journal_skills",
    Base.metadata,
    Column("journal_id", ForeignKey("journals.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True),
)

journal_tags = Table(
    "journal_tags",
    Base.metadata,
    Column("journal_id", ForeignKey("journals.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Journal(Base, TimestampMixin):
    __tablename__ = "journals"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    category: Mapped[str] = mapped_column(String(50), index=True, default="Other", nullable=False)

    user: Mapped["User"] = relationship(back_populates="journals")  # noqa: F821
    summary: Mapped["Summary | None"] = relationship(
        back_populates="journal", cascade="all, delete-orphan", uselist=False
    )
    skills: Mapped[list["Skill"]] = relationship(
        secondary=journal_skills, back_populates="journals"
    )
    tags: Mapped[list["Tag"]] = relationship(secondary=journal_tags, back_populates="journals")


class Summary(Base, TimestampMixin):
    __tablename__ = "summaries"

    id: Mapped[int] = mapped_column(primary_key=True)
    journal_id: Mapped[int] = mapped_column(
        ForeignKey("journals.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    short_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    professional_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)

    journal: Mapped["Journal"] = relationship(back_populates="summary")


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)

    journals: Mapped[list["Journal"]] = relationship(
        secondary=journal_skills, back_populates="skills"
    )


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)

    journals: Mapped[list["Journal"]] = relationship(
        secondary=journal_tags, back_populates="tags"
    )


class Embedding(Base):
    __tablename__ = "embeddings"

    id: Mapped[int] = mapped_column(primary_key=True)
    journal_id: Mapped[int] = mapped_column(
        ForeignKey("journals.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    # Stored as JSON list of floats for portability; a pgvector column can be
    # swapped in for production once the AI layer is wired up.
    embedding_vector: Mapped[list[float]] = mapped_column(JSON, default=list, nullable=False)
    dim: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
