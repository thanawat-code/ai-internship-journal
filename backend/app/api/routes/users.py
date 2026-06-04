"""User profile routes."""

from fastapi import APIRouter

from app.api.deps import AuthDep, CurrentUser
from app.schemas.user import UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def read_me(current_user: CurrentUser) -> UserRead:
    return UserRead.model_validate(current_user)


@router.patch("/me", response_model=UserRead)
def update_me(data: UserUpdate, current_user: CurrentUser, auth: AuthDep) -> UserRead:
    updated = auth.update_profile(current_user.id, data)
    return UserRead.model_validate(updated)
