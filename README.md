# 🎓 Юмакс CRM

CRM-система для образовательного центра «Юмакс». Автоматизация приемной комиссии, обработка заявок, управление курсами и пользователями.

## Стек технологий

- **Backend:** Python 3.11+, FastAPI
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **База данных:** PostgreSQL 15+
- **ORM:** SQLAlchemy 2.0
- **Аутентификация:** JWT + bcrypt

## Установка и запуск

### 1. Установка PostgreSQL

Создайте базу данных:
```bash
createdb yumax_crm
# или через psql: CREATE DATABASE yumax_crm;
```

### 2. Настройка окружения

```bash
cp .env.example .env
# Отредактируйте .env при необходимости:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/yumax_crm
```

### 3. Установка зависимостей

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Инициализация базы данных

Вариант A — через SQL-скрипт:
```bash
psql -d yumax_crm -f sql/init.sql
```

Вариант B — через SQLAlchemy:
```bash
python scripts/init_db.py
```

### 5. Импорт тестовых данных

```bash
python scripts/import_data.py
```

### 6. Запуск сервера

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Откройте в браузере: http://localhost:8000

## Тестовые доступы

| Логин | Пароль | Роль |
|-------|--------|------|
| `admin` | `admin` | Администратор |
| `sidorova_e` | `12345` | Старший менеджер |
| `petrov_a` | `12345` | Менеджер |
| `orlova_n` | `12345` | Менеджер |
| `mironova_y` | `12345` | Менеджер |

## Структура проекта

```
yumax-crm/
├── app/               # Backend FastAPI
├── frontend/          # HTML/CSS/JS
├── scripts/           # Утилиты (инициализация, импорт)
├── sql/               # SQL-скрипты
├── docs/              # ER-диаграмма
├── requirements.txt
└── README.md
```

## Возможности

- 🔐 JWT-авторизация с ролевой моделью
- 📋 Реестр заявок с визуальной индикацией статусов
- 🔍 Поиск и фильтрация заявок
- 📚 Управление каталогом курсов
- 👥 Управление пользователями (только админ)
- ✅ Валидация данных на backend и frontend
- 📱 Адаптивный интерфейс
# CRM--
