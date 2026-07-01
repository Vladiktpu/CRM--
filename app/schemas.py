"""Pydantic схемы для валидации данных."""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
import re

from pydantic import BaseModel, Field, EmailStr, field_validator, ConfigDict


# ─── Справочники ───

class RoleBase(BaseModel):
    role_name: str = Field(..., min_length=1, max_length=50)

class RoleOut(RoleBase):
    role_id: int
    model_config = ConfigDict(from_attributes=True)


class SourceBase(BaseModel):
    source_name: str = Field(..., min_length=1, max_length=50)

class SourceOut(SourceBase):
    source_id: int
    model_config = ConfigDict(from_attributes=True)


class StatusBase(BaseModel):
    status_name: str = Field(..., min_length=1, max_length=50)
    color_code: str = Field(default="#ffffff", max_length=7)
    sort_order: int = Field(default=0)

class StatusOut(StatusBase):
    status_id: int
    model_config = ConfigDict(from_attributes=True)


# ─── Курсы ───

class CourseBase(BaseModel):
    course_name: str = Field(..., min_length=1, max_length=150)
    subject: str = Field(..., min_length=1, max_length=50)
    exam_type: str = Field(..., pattern=r"^(ОГЭ|ЕГЭ)$")
    grade: int = Field(..., ge=9, le=11)
    format: str = Field(..., pattern=r"^(Онлайн|Очно|Смешанный)$")
    price: Decimal = Field(..., ge=0)
    start_date: date
    free_seats: int = Field(..., ge=0)
    is_active: bool = True

class CourseCreate(CourseBase):
    pass

class CourseUpdate(CourseBase):
    pass

class CourseOut(CourseBase):
    course_id: int
    model_config = ConfigDict(from_attributes=True)


# ─── Пользователи ───

class UserBase(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=150)
    login: str = Field(..., min_length=2, max_length=50)
    role_id: int = Field(..., ge=1)
    is_active: bool = True

class UserCreate(UserBase):
    password: str = Field(..., min_length=3, max_length=50)

class UserUpdate(UserBase):
    password: Optional[str] = Field(default=None, min_length=3, max_length=50)

class UserOut(UserBase):
    user_id: int
    created_at: Optional[datetime] = None
    role_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)


# ─── Заявки ───

class ApplicationBase(BaseModel):
    student_full_name: str = Field(..., min_length=3, max_length=150)
    grade: int = Field(..., ge=9, le=11)
    parent_full_name: Optional[str] = Field(default=None, max_length=150)
    phone: str = Field(..., min_length=10, max_length=20)
    email: Optional[EmailStr] = None
    course_id: int = Field(..., ge=1)
    source_id: int = Field(..., ge=1)
    status_id: int = Field(..., ge=1)
    manager_id: Optional[int] = Field(default=None, ge=1)
    next_contact_date: date
    comment: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("student_full_name")
    @classmethod
    def validate_student_name(cls, v: str) -> str:
        v = v.strip()
        if len(v.split()) < 2:
            raise ValueError("ФИО ученика должно содержать минимум 2 слова")
        if not re.match(r"^[А-Яа-яЁёA-Za-z\-\s]+$", v):
            raise ValueError("ФИО должно содержать только буквы, пробелы и дефисы")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        digits = re.sub(r"\D", "", v)
        if len(digits) < 10:
            raise ValueError("Телефон должен содержать минимум 10 цифр")
        # Нормализуем к виду 7XXXXXXXXXX
        if digits.startswith("8") and len(digits) == 11:
            digits = "7" + digits[1:]
        elif not digits.startswith("7") and len(digits) == 10:
            digits = "7" + digits
        return digits

class ApplicationCreate(ApplicationBase):
    pass

class ApplicationUpdate(ApplicationBase):
    pass

class ApplicationOut(ApplicationBase):
    application_id: int
    created_at: date
    updated_at: Optional[datetime] = None
    is_deleted: bool = False
    course_name: Optional[str] = None
    source_name: Optional[str] = None
    status_name: Optional[str] = None
    status_color: Optional[str] = None
    manager_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)


class CommentCreate(BaseModel):
    comment_text: str = Field(..., min_length=1, max_length=2000)

class CommentOut(BaseModel):
    comment_id: int
    application_id: int
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    comment_text: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ─── Аутентификация ───

class LoginRequest(BaseModel):
    login: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class CurrentUserOut(BaseModel):
    user_id: int
    full_name: str
    login: str
    role_id: int
    role_name: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)
