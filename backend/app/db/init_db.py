"""Create tables directly from metadata (used as a migration fallback)."""

import app.models  # noqa: F401
from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created.")
