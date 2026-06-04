"""Journal, summary and related schemas."""

from datetime import date as date_type
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Category(StrEnum):
    development = "Development"
    networking = "Networking"
    devops = "DevOps"
    security = "Security"
    documentation = "Documentation"
    research = "Research"
    meeting = "Meeting"
    other = "Other"


class SummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    short_summary: str
    professional_summary: str


class NamedRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class JournalBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    date: date_type
    hours: float = Field(default=0.0, ge=0, le=24)
    category: Category = Category.other


class JournalCreate(JournalBase):
    tags: list[str] = Field(default_factory=list)


class JournalUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = Field(default=None, min_length=1)
    date: date_type | None = None
    hours: float | None = Field(default=None, ge=0, le=24)
    category: Category | None = None
    tags: list[str] | None = None


class JournalRead(JournalBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    summary: SummaryRead | None = None
    skills: list[NamedRead] = Field(default_factory=list)
    tags: list[NamedRead] = Field(default_factory=list)


class JournalList(BaseModel):
    items: list[JournalRead]
    total: int
    page: int
    page_size: int
