"""Создание таблиц через SQLAlchemy."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sqlalchemy import create_engine, text
from app.config import DATABASE_URL
from app.database import engine, Base

# Создаем базу данных если не существует
if "/" in DATABASE_URL:
    base_url = DATABASE_URL.rsplit("/", 1)[0]
    db_name = DATABASE_URL.rsplit("/", 1)[1]
    temp_engine = create_engine(base_url + "/postgres", isolation_level="AUTOCOMMIT")
    with temp_engine.connect() as conn:
        result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname='{db_name}'"))
        if not result.fetchone():
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            print(f"База данных {db_name} создана")
    temp_engine.dispose()

if __name__ == "__main__":
    print("Создание таблиц...")
    Base.metadata.create_all(bind=engine)
    print("Готово.")
