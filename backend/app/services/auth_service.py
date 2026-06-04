"""Service layer for authentication and user accounts."""

from sqlalchemy.orm import Session

from app.core.exceptions import AuthError, ConflictError, NotFoundError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AccessToken, TokenPair
from app.schemas.user import UserCreate, UserUpdate


class AuthService:
    def __init__(self, db: Session) -> None:
        self.users = UserRepository(db)

    def register(self, data: UserCreate) -> User:
        if self.users.get_by_email(data.email):
            raise ConflictError("A user with this email already exists.")
        user = User(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            university=data.university,
            company=data.company,
            position=data.position,
            internship_start=data.internship_start,
            internship_end=data.internship_end,
        )
        return self.users.create(user)

    def authenticate(self, email: str, password: str) -> User:
        user = self.users.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise AuthError("Invalid email or password.")
        return user

    def issue_tokens(self, user: User) -> TokenPair:
        return TokenPair(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )

    def refresh(self, refresh_token: str) -> AccessToken:
        payload = decode_token(refresh_token, "refresh")
        if not payload:
            raise AuthError("Invalid or expired refresh token.")
        user = self.users.get(int(payload["sub"]))
        if not user:
            raise AuthError("User no longer exists.")
        return AccessToken(access_token=create_access_token(user.id))

    def get_user(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("User not found.")
        return user

    def update_profile(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_user(user_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        return self.users.update(user)
