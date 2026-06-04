"""FastAPI dependency-injection helpers."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.ai.base import AIService
from app.ai.factory import get_ai_service
from app.core.config import settings
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import AuthService
from app.services.journal_service import JournalService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")

DbSession = Annotated[Session, Depends(get_db)]


def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(db)


def get_ai(  # thin wrapper so routes can depend on the interface
) -> AIService:
    return get_ai_service()


def get_journal_service(
    db: DbSession, ai: Annotated[AIService, Depends(get_ai)]
) -> JournalService:
    return JournalService(db, ai)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token, "access")
    if not payload or "sub" not in payload:
        raise credentials_exc
    try:
        user = auth.get_user(int(payload["sub"]))
    except Exception as exc:  # noqa: BLE001 - normalize to 401
        raise credentials_exc from exc
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
AuthDep = Annotated[AuthService, Depends(get_auth_service)]
JournalDep = Annotated[JournalService, Depends(get_journal_service)]
