"""Роутеры справочников (источники, статусы, роли)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Source, Status, Role, User
from app.schemas import SourceOut, StatusOut, RoleOut
from app.dependencies import get_current_user, require_any_manager

router = APIRouter(prefix="/api", tags=["Dictionaries"])


@router.get("/sources", response_model=list[SourceOut])
def get_sources(db: Session = Depends(get_db), current_user: User = Depends(require_any_manager)):
    return db.query(Source).order_by(Source.source_id).all()


@router.get("/statuses", response_model=list[StatusOut])
def get_statuses(db: Session = Depends(get_db), current_user: User = Depends(require_any_manager)):
    return db.query(Status).order_by(Status.sort_order, Status.status_id).all()


@router.get("/roles", response_model=list[RoleOut])
def get_roles(db: Session = Depends(get_db), current_user: User = Depends(require_any_manager)):
    return db.query(Role).order_by(Role.role_id).all()
