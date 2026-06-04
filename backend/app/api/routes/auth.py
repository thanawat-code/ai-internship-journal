"""Authentication routes."""

from fastapi import APIRouter, HTTPException, Request, status

from app.api.deps import AuthDep
from app.core.exceptions import AuthError, ConflictError
from app.core.limiter import limiter
from app.schemas.auth import AccessToken, AuthResponse, LoginRequest, RefreshRequest, TokenPair
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register(request: Request, data: UserCreate, auth: AuthDep) -> AuthResponse:
    try:
        user = auth.register(data)
    except ConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    tokens = auth.issue_tokens(user)
    return AuthResponse(user=UserRead.model_validate(user), tokens=tokens)


@router.post("/login", response_model=AuthResponse)
@limiter.limit("10/minute")
def login(request: Request, data: LoginRequest, auth: AuthDep) -> AuthResponse:
    try:
        user = auth.authenticate(data.email, data.password)
    except AuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc
    tokens = auth.issue_tokens(user)
    return AuthResponse(user=UserRead.model_validate(user), tokens=tokens)


@router.post("/refresh", response_model=AccessToken)
def refresh(data: RefreshRequest, auth: AuthDep) -> AccessToken:
    try:
        return auth.refresh(data.refresh_token)
    except AuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout() -> None:
    # Tokens are stateless; the client discards them. Endpoint exists for parity
    # and is where token-revocation/blacklisting would be added later.
    return None


# Re-exported for tests/imports convenience.
__all__ = ["router", "TokenPair"]
