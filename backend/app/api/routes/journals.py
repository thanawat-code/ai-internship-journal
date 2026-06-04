"""Journal CRUD and search routes."""

from datetime import date

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser, JournalDep
from app.core.exceptions import NotFoundError
from app.schemas.journal import (
    JournalCreate,
    JournalList,
    JournalRead,
    JournalUpdate,
)

router = APIRouter(prefix="/journals", tags=["journals"])


@router.get("", response_model=JournalList)
def list_journals(
    current_user: CurrentUser,
    service: JournalDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = None,
    category: str | None = None,
    skill: str | None = None,
    tag: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> JournalList:
    items, total = service.list(
        current_user.id,
        page=page,
        page_size=page_size,
        search=search,
        category=category,
        skill=skill,
        tag=tag,
        date_from=date_from,
        date_to=date_to,
    )
    return JournalList(
        items=[JournalRead.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=JournalRead, status_code=status.HTTP_201_CREATED)
def create_journal(
    data: JournalCreate, current_user: CurrentUser, service: JournalDep
) -> JournalRead:
    journal = service.create(current_user.id, data)
    return JournalRead.model_validate(journal)


@router.get("/{journal_id}", response_model=JournalRead)
def get_journal(
    journal_id: int, current_user: CurrentUser, service: JournalDep
) -> JournalRead:
    try:
        journal = service.get(journal_id, current_user.id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return JournalRead.model_validate(journal)


@router.put("/{journal_id}", response_model=JournalRead)
def update_journal(
    journal_id: int, data: JournalUpdate, current_user: CurrentUser, service: JournalDep
) -> JournalRead:
    try:
        journal = service.update(journal_id, current_user.id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return JournalRead.model_validate(journal)


@router.delete("/{journal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_journal(
    journal_id: int, current_user: CurrentUser, service: JournalDep
) -> None:
    try:
        service.delete(journal_id, current_user.id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
