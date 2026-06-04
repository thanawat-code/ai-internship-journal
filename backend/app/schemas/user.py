"""User and profile schemas."""

from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    university: str | None = None
    company: str | None = None
    position: str | None = None
    internship_start: date | None = None
    internship_end: date | None = None


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    university: str | None = None
    company: str | None = None
    position: str | None = None
    internship_start: date | None = None
    internship_end: date | None = None


class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
