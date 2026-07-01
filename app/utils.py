"""Вспомогательные функции."""
from datetime import date
from sqlalchemy.orm import Session
from app.models import Application, Status


def check_overdue(application: Application) -> bool:
    """Проверяет, просрочена ли заявка.
    Просрочена = next_contact_date < сегодня И статус НЕ 'Записан на курс' И НЕ 'Отказ'.
    """
    if not application.next_contact_date:
        return False
    if application.status and application.status.status_name in ("Записан на курс", "Отказ"):
        return False
    return application.next_contact_date < date.today()


def get_status_by_name(db: Session, name: str) -> Status | None:
    return db.query(Status).filter(Status.status_name == name).first()
