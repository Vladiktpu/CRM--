"""CRUD пользователей (только администратор)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Role
from app.schemas import UserCreate, UserUpdate, UserOut
from app.auth import get_password_hash
from app.dependencies import require_admin, get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])


def _user_out(user: User) -> UserOut:
    return UserOut(
        user_id=user.user_id,
        full_name=user.full_name,
        login=user.login,
        role_id=user.role_id,
        is_active=user.is_active,
        created_at=user.created_at,
        role_name=user.role.role_name if user.role else None
    )


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    users = db.query(User).order_by(User.user_id).all()
    return [_user_out(u) for u in users]


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return _user_out(user)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    existing = db.query(User).filter(User.login == data.login).first()
    if existing:
        raise HTTPException(status_code=400, detail="Логин уже занят")
    user = User(
        full_name=data.full_name,
        login=data.login,
        password_hash=get_password_hash(data.password),
        role_id=data.role_id,
        is_active=data.is_active
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if data.login != user.login:
        existing = db.query(User).filter(User.login == data.login).first()
        if existing:
            raise HTTPException(status_code=400, detail="Логин уже занят")
    user.full_name = data.full_name
    user.login = data.login
    user.role_id = data.role_id
    user.is_active = data.is_active
    if data.password:
        user.password_hash = get_password_hash(data.password)
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if user.user_id == current_user.user_id:
        raise HTTPException(status_code=400, detail="Нельзя удалить самого себя")
    # Проверка: нельзя удалить последнего администратора
    if user.role and user.role.role_name == "Администратор":
        admin_count = db.query(User).join(Role).filter(
            Role.role_name == "Администратор",
            User.is_active == True
        ).count()
        if admin_count <= 1:
            raise HTTPException(status_code=400, detail="Нельзя удалить последнего администратора")
    db.delete(user)
    db.commit()
    return None
