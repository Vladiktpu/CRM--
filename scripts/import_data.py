"""Импорт тестовых данных в базу данных."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Role, User, Source, Status, Course, Application
from app.auth import get_password_hash

# Базовая дата для Excel serial (30 декабря 1899)
EXCEL_SERIAL_BASE = date(1899, 12, 30)


def serial_to_date(serial):
    """Конвертирует Excel serial number в Python date."""
    if serial is None:
        return None
    try:
        return EXCEL_SERIAL_BASE + timedelta(days=int(serial))
    except (ValueError, TypeError):
        return None


def init_data():
    db = SessionLocal()
    try:
        print("=== Импорт тестовых данных ===")

        # 1. Роли
        print("1. Импорт ролей...")
        roles = ["Администратор", "Старший менеджер", "Менеджер"]
        role_map = {}
        for r in roles:
            obj = db.query(Role).filter(Role.role_name == r).first()
            if not obj:
                obj = Role(role_name=r)
                db.add(obj)
                db.flush()
            role_map[r] = obj.role_id
            print(f"   Роль '{r}' -> ID {obj.role_id}")
        db.commit()

        # 2. Пользователи
        print("\n2. Импорт пользователей...")
        users_data = [
            (1, "Петров Антон Сергеевич", "Менеджер", "petrov_a", "12345"),
            (2, "Сидорова Елена Викторовна", "Старший менеджер", "sidorova_e", "12345"),
            (3, "Орлова Наталья Сергеевна", "Менеджер", "orlova_n", "12345"),
            (4, "Кузнецов Игорь Павлович", "Администратор", "admin", "admin"),
            (5, "Миронова Юлия Андреевна", "Менеджер", "mironova_y", "12345"),
        ]
        user_map = {}
        for uid, name, role, login, pwd in users_data:
            obj = db.query(User).filter(User.user_id == uid).first()
            if not obj:
                obj = User(
                    user_id=uid,
                    full_name=name,
                    login=login,
                    password_hash=get_password_hash(pwd),
                    role_id=role_map[role],
                    is_active=True
                )
                db.add(obj)
                db.flush()
            user_map[uid] = obj.user_id
            print(f"   Пользователь '{name}' -> ID {obj.user_id}")
        db.commit()

        # 3. Источники
        print("\n3. Импорт источников...")
        sources = [
            (1, "Сайт"),
            (2, "Телефон"),
            (3, "Telegram"),
            (4, "VK"),
            (5, "Рекомендация"),
        ]
        source_map = {}
        for sid, name in sources:
            obj = db.query(Source).filter(Source.source_id == sid).first()
            if not obj:
                obj = Source(source_id=sid, source_name=name)
                db.add(obj)
                db.flush()
            source_map[sid] = obj.source_id
            print(f"   Источник '{name}' -> ID {obj.source_id}")
        db.commit()

        # 4. Статусы
        print("\n4. Импорт статусов...")
        statuses = [
            (1, "Новая", "#e3f2fd", 1),
            (2, "В работе", "#ffffff", 2),
            (3, "Ожидает звонка", "#fff9c4", 3),
            (4, "Записан на курс", "#c8e6c9", 4),
            (5, "Отказ", "#e0e0e0", 5),
            (6, "Просрочена", "#ffcdd2", 6),
        ]
        status_map = {}
        for sid, name, color, order in statuses:
            obj = db.query(Status).filter(Status.status_id == sid).first()
            if not obj:
                obj = Status(
                    status_id=sid,
                    status_name=name,
                    color_code=color,
                    sort_order=order
                )
                db.add(obj)
                db.flush()
            status_map[sid] = obj.status_id
            print(f"   Статус '{name}' -> ID {obj.status_id}")
        db.commit()

        # 5. Курсы
        print("\n5. Импорт курсов...")
        courses_data = [
            (201, "ОГЭ Математика Интенсив", "Математика", "ОГЭ", 9, "Онлайн", 15000, 46266, 12),
            (202, "ОГЭ Русский Базовый", "Русский язык", "ОГЭ", 9, "Очно", 14000, 46270, 8),
            (203, "ЕГЭ Русский Премиум", "Русский язык", "ЕГЭ", 11, "Онлайн", 22000, 46275, 5),
            (204, "ЕГЭ Информатика PRO", "Информатика", "ЕГЭ", 10, "Онлайн", 25000, 46280, 3),
            (205, "ЕГЭ Математика Профиль", "Математика", "ЕГЭ", 11, "Очно", 23000, 46277, 0),
            (206, "ЕГЭ Обществознание Эксперт", "Обществознание", "ЕГЭ", 11, "Смешанный", 21000, 46285, 7),
            (207, "ОГЭ Информатика Старт", "Информатика", "ОГЭ", 9, "Онлайн", 13500, 46268, 10),
            (208, "ЕГЭ Английский Максимум", "Английский язык", "ЕГЭ", 11, "Онлайн", 24000, 46283, 4),
        ]
        course_map = {}
        for cid, name, subj, exam, grade, fmt, price, serial, seats in courses_data:
            obj = db.query(Course).filter(Course.course_id == cid).first()
            start_dt = serial_to_date(serial)
            if not obj:
                obj = Course(
                    course_id=cid,
                    course_name=name,
                    subject=subj,
                    exam_type=exam,
                    grade=grade,
                    format=fmt,
                    price=price,
                    start_date=start_dt,
                    free_seats=seats,
                    is_active=True
                )
                db.add(obj)
                db.flush()
            course_map[cid] = obj.course_id
            print(f"   Курс '{name}' -> ID {obj.course_id}, старт: {start_dt}")
        db.commit()

        # 6. Заявки
        print("\n6. Импорт заявок...")
        apps_data = [
            (1001, 46082, "Иванов Артем Сергеевич", 9, "Иванова Марина Петровна", "79991234567", "artem@mail.ru", 201, 1, 1, 1, 46084, "Перезвонить вечером"),
            (1002, 46083, "Смирнова Анна Олеговна", 11, "Смирнов Олег Викторович", "79997654321", "anna@mail.ru", 203, 2, 2, 2, 46085, "Интересует онлайн формат"),
            (1003, 46084, "Кузнецов Максим Игоревич", 10, "Кузнецова Светлана Андреевна", "79995554433", "max@mail.ru", 204, 3, 3, 1, 46086, "Запросил консультацию"),
            (1004, 46085, "Попова Дарья Сергеевна", 9, "Попова Ирина Викторовна", "79998887766", "daria@mail.ru", 202, 4, 4, 3, 46087, "Успешно оформлена"),
            (1005, 46086, "Васильев Кирилл Андреевич", 11, "Васильева Елена Павловна", "79990001122", "kirill@mail.ru", 206, 1, 5, 2, 46088, "Выбрали другую школу"),
            (1006, 46087, "Морозова София Алексеевна", 10, "Морозова Ольга Дмитриевна", "79991112233", "sofia@mail.ru", 205, 1, 1, 1, 46089, "Оставили заявку ночью"),
            (1007, 46088, "Егоров Никита Романович", 9, "Егорова Мария Сергеевна", "79994445566", None, 201, 2, 6, 3, 46088, "Не дозвонились"),
            (1008, 46089, "Федорова Алиса Денисовна", 11, "Федоров Денис Олегович", "79997778899", "alisa@mail.ru", 204, 5, 2, 2, 46091, "Готовы к оплате"),
        ]
        for aid, serial, student, grade, parent, phone, email, cid, sid, stid, mid, next_serial, comment in apps_data:
            obj = db.query(Application).filter(Application.application_id == aid).first()
            created_dt = serial_to_date(serial)
            next_dt = serial_to_date(next_serial)
            if not obj:
                obj = Application(
                    application_id=aid,
                    created_at=created_dt,
                    student_full_name=student,
                    grade=grade,
                    parent_full_name=parent,
                    phone=phone,
                    email=email,
                    course_id=course_map[cid],
                    source_id=source_map[sid],
                    status_id=status_map[stid],
                    manager_id=user_map.get(mid),
                    next_contact_date=next_dt,
                    comment=comment,
                    is_deleted=False
                )
                db.add(obj)
                print(f"   Заявка #{aid}: ученик={student}, создана={created_dt}, след.контакт={next_dt}")
        db.commit()

        print("\n✅ Импорт завершен успешно!")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Ошибка импорта: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_data()
