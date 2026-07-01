"""Роутер аутентификации."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import authenticate_user, create_access_token, get_password_hash
from app.schemas import LoginRequest, TokenResponse, CurrentUserOut
from app.dependencies import get_current_user
from app.models import User, Role

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(form_data: LoginRequest, db: Session = Depends(get_db)):
    """Вход в систему. Возвращает JWT токен."""
    user = authenticate_user(db, form_data.login, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": str(user.user_id)})
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=CurrentUserOut(
            user_id=user.user_id,
            full_name=user.full_name,
            login=user.login,
            role_id=user.role_id,
            role_name=user.role.role_name if user.role else "",
            is_active=user.is_active
        )
    )


@router.get("/me", response_model=CurrentUserOut)
def read_me(current_user: User = Depends(get_current_user)):
    """Информация о текущем пользователе."""
    return CurrentUserOut(
        user_id=current_user.user_id,
        full_name=current_user.full_name,
        login=current_user.login,
        role_id=current_user.role_id,
        role_name=current_user.role.role_name if current_user.role else "",
        is_active=current_user.is_active
    )
