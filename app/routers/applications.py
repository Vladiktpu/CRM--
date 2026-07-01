"""Роутер заявок — центральный элемент CRM."""
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import or_, func, and_
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Application, Course, Source, Status, User, Role, CommentHistory
from app.schemas import ApplicationCreate, ApplicationUpdate, ApplicationOut, CommentCreate, CommentOut
from app.dependencies import get_current_user, require_admin, require_senior_or_admin, require_any_manager
from app.utils import check_overdue

router = APIRouter(prefix="/api/applications", tags=["Applications"])


def _can_access(app: Application, user: User) -> bool:
    """Проверяет, имеет ли пользователь доступ к заявке."""
    role = user.role.role_name if user.role else ""
    if role == "Администратор":
        return True
    if role in ("Старший менеджер", "Менеджер"):
        return True  # фильтрация по менеджеру делается в запросе
    return False


def _app_out(app: Application) -> ApplicationOut:
    return ApplicationOut(
        application_id=app.application_id,
        created_at=app.created_at,
        student_full_name=app.student_full_name,
        grade=app.grade,
        parent_full_name=app.parent_full_name,
        phone=app.phone,
        email=app.email,
        course_id=app.course_id,
        source_id=app.source_id,
        status_id=app.status_id,
        manager_id=app.manager_id,
        next_contact_date=app.next_contact_date,
        comment=app.comment,
        is_deleted=app.is_deleted,
        updated_at=app.updated_at,
        course_name=app.course.course_name if app.course else None,
        source_name=app.source.source_name if app.source else None,
        status_name=app.status.status_name if app.status else None,
        status_color=app.status.color_code if app.status else None,
        manager_name=app.manager.full_name if app.manager else None,
    )


@router.get("", response_model=list[ApplicationOut])
def list_applications(
    search: Optional[str] = Query(None, description="Поиск по ФИО, телефону или email"),
    status_id: Optional[int] = Query(None),
    subject: Optional[str] = Query(None, description="Фильтр по предмету"),
    source_id: Optional[int] = Query(None),
    manager_id: Optional[int] = Query(None),
    overdue_only: bool = Query(False, description="Только просроченные"),
    sort_by: str = Query("created_at", pattern="^(created_at|next_contact_date)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Список заявок с фильтрацией, поиском и сортировкой."""
    role = current_user.role.role_name if current_user.role else ""

    query = db.query(Application).options(
        joinedload(Application.course),
        joinedload(Application.source),
        joinedload(Application.status),
        joinedload(Application.manager)
    ).filter(Application.is_deleted == False)

    # Фильтрация по роли
    if role == "Менеджер":
        query = query.filter(Application.manager_id == current_user.user_id)
    elif role in ("Администратор", "Старший менеджер"):
        if manager_id is not None:
            query = query.filter(Application.manager_id == manager_id)
    else:
        raise HTTPException(status_code=403, detail="Недостаточно прав")

    # Поиск
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Application.student_full_name.ilike(search_term),
                Application.phone.ilike(search_term),
                Application.email.ilike(search_term)
            )
        )

    # Фильтры
    if status_id is not None:
        query = query.filter(Application.status_id == status_id)
    if subject:
        query = query.join(Course).filter(Course.subject.ilike(f"%{subject}%"))
    if source_id is not None:
        query = query.filter(Application.source_id == source_id)

    # Просроченные
    if overdue_only:
        today = date.today()
        subquery = db.query(Status.status_id).filter(Status.status_name.in_(["Записан на курс", "Отказ"])).subquery()
        query = query.filter(
            Application.next_contact_date < today,
            ~Application.status_id.in_(subquery)
        )

    # Сортировка
    sort_column = Application.created_at if sort_by == "created_at" else Application.next_contact_date
    if sort_order == "desc":
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()
    query = query.order_by(sort_column)

    apps = query.all()
    return [_app_out(a) for a in apps]


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    app = db.query(Application).options(
        joinedload(Application.course),
        joinedload(Application.source),
        joinedload(Application.status),
        joinedload(Application.manager)
    ).filter(Application.application_id == application_id, Application.is_deleted == False).first()
    if not app:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    role = current_user.role.role_name if current_user.role else ""
    if role == "Менеджер" and app.manager_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой заявке")
    return _app_out(app)


@router.post("", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def create_application(data: ApplicationCreate, db: Session = Depends(get_db), current_user: User = Depends(require_any_manager)):
    # Проверка даты
    if data.next_contact_date < date.today():
        raise HTTPException(status_code=400, detail="Дата следующего контакта не может быть в прошлом")

    # Проверка курса
    course = db.query(Course).filter(Course.course_id == data.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")

    # Проверка статуса "Записан на курс"
    status_obj = db.query(Status).filter(Status.status_id == data.status_id).first()
    if status_obj and status_obj.status_name == "Записан на курс":
        if course.free_seats <= 0:
            raise HTTPException(status_code=400, detail="На курсе нет свободных мест")
        course.free_seats -= 1

    # Проверка прав на назначение менеджера
    role = current_user.role.role_name if current_user.role else ""
    if role == "Менеджер":
        data.manager_id = current_user.user_id
    elif role == "Старший менеджер" and data.manager_id is None:
        data.manager_id = current_user.user_id

    app = Application(**data.model_dump())
    db.add(app)
    db.commit()
    db.refresh(app)

    # Лог комментария
    if data.comment:
        ch = CommentHistory(application_id=app.application_id, user_id=current_user.user_id, comment_text=data.comment)
        db.add(ch)
        db.commit()

    db.refresh(app)
    return _app_out(app)


@router.put("/{application_id}", response_model=ApplicationOut)
def update_application(
    application_id: int,
    data: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_manager)
):
    app = db.query(Application).options(joinedload(Application.course), joinedload(Application.status)).filter(
        Application.application_id == application_id, Application.is_deleted == False
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    role = current_user.role.role_name if current_user.role else ""
    if role == "Менеджер" and app.manager_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой заявке")

    # Валидация даты
    if data.next_contact_date < app.created_at:
        raise HTTPException(status_code=400, detail="Дата следующего контакта не может быть раньше даты создания")

    old_status_name = app.status.status_name if app.status else None
    new_status = db.query(Status).filter(Status.status_id == data.status_id).first()
    new_status_name = new_status.status_name if new_status else None

    # Логика свободных мест
    if old_status_name != new_status_name:
        if new_status_name == "Записан на курс":
            if app.course.free_seats <= 0:
                raise HTTPException(status_code=400, detail="На курсе нет свободных мест")
            app.course.free_seats -= 1
        elif old_status_name == "Записан на курс":
            app.course.free_seats += 1

    # Обновление полей
    for field in ["student_full_name", "grade", "parent_full_name", "phone", "email",
                  "course_id", "source_id", "status_id", "next_contact_date", "comment"]:
        setattr(app, field, getattr(data, field))

    # Проверка прав на смену менеджера
    if role == "Менеджер":
        app.manager_id = current_user.user_id
    else:
        app.manager_id = data.manager_id

    db.commit()
    db.refresh(app)

    # Лог комментария если изменился
    if data.comment and data.comment != app.comment:
        ch = CommentHistory(application_id=app.application_id, user_id=current_user.user_id, comment_text=data.comment)
        db.add(ch)
        db.commit()

    db.refresh(app)
    return _app_out(app)


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_senior_or_admin)):
    app = db.query(Application).filter(Application.application_id == application_id, Application.is_deleted == False).first()
    if not app:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    role = current_user.role.role_name if current_user.role else ""
    if role == "Менеджер" and app.manager_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой заявке")

    # Soft delete
    app.is_deleted = True
    db.commit()
    return None


# ─── Комментарии ───

@router.post("/{application_id}/comments", response_model=CommentOut)
def add_comment(application_id: int, data: CommentCreate, db: Session = Depends(get_db), current_user: User = Depends(require_any_manager)):
    app = db.query(Application).filter(Application.application_id == application_id, Application.is_deleted == False).first()
    if not app:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    role = current_user.role.role_name if current_user.role else ""
    if role == "Менеджер" and app.manager_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой заявке")

    ch = CommentHistory(application_id=application_id, user_id=current_user.user_id, comment_text=data.comment_text)
    db.add(ch)
    db.commit()
    db.refresh(ch)
    return CommentOut(
        comment_id=ch.comment_id,
        application_id=ch.application_id,
        user_id=ch.user_id,
        user_name=ch.user.full_name if ch.user else None,
        comment_text=ch.comment_text,
        created_at=ch.created_at
    )


@router.get("/{application_id}/comments", response_model=list[CommentOut])
def list_comments(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_any_manager)):
    app = db.query(Application).filter(Application.application_id == application_id, Application.is_deleted == False).first()
    if not app:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    role = current_user.role.role_name if current_user.role else ""
    if role == "Менеджер" and app.manager_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой заявке")

    comments = db.query(CommentHistory).options(joinedload(CommentHistory.user)).filter(
        CommentHistory.application_id == application_id
    ).order_by(CommentHistory.created_at.desc()).all()

    return [
        CommentOut(
            comment_id=c.comment_id,
            application_id=c.application_id,
            user_id=c.user_id,
            user_name=c.user.full_name if c.user else None,
            comment_text=c.comment_text,
            created_at=c.created_at
        ) for c in comments
    ]
