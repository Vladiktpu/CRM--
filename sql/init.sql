-- Создание базы данных (выполнить отдельно: CREATE DATABASE yumax_crm;)

CREATE TABLE IF NOT EXISTS roles (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    login VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INTEGER NOT NULL REFERENCES roles(role_id) ON DELETE RESTRICT,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sources (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS statuses (
    status_id SERIAL PRIMARY KEY,
    status_name VARCHAR(50) NOT NULL UNIQUE,
    color_code VARCHAR(7) NOT NULL DEFAULT '#ffffff',
    sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS courses (
    course_id SERIAL PRIMARY KEY,
    course_name VARCHAR(150) NOT NULL,
    subject VARCHAR(50) NOT NULL,
    exam_type VARCHAR(10) NOT NULL CHECK (exam_type IN ('ОГЭ', 'ЕГЭ')),
    grade INTEGER NOT NULL CHECK (grade IN (9, 10, 11)),
    format VARCHAR(20) NOT NULL CHECK (format IN ('Онлайн', 'Очно', 'Смешанный')),
    price NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    start_date DATE NOT NULL,
    free_seats INTEGER NOT NULL DEFAULT 0 CHECK (free_seats >= 0),
    is_active BOOLEAN DEFAULT TRUE NOT NULL
);

CREATE TABLE IF NOT EXISTS applications (
    application_id SERIAL PRIMARY KEY,
    created_at DATE NOT NULL DEFAULT CURRENT_DATE,
    student_full_name VARCHAR(150) NOT NULL,
    grade INTEGER NOT NULL CHECK (grade IN (9, 10, 11)),
    parent_full_name VARCHAR(150),
    phone VARCHAR(20) NOT NULL CHECK (phone <> ''),
    email VARCHAR(100),
    course_id INTEGER NOT NULL REFERENCES courses(course_id) ON DELETE RESTRICT,
    source_id INTEGER NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    status_id INTEGER NOT NULL REFERENCES statuses(status_id) ON DELETE RESTRICT,
    manager_id INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
    next_contact_date DATE NOT NULL,
    comment TEXT,
    is_deleted BOOLEAN DEFAULT FALSE NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comments_history (
    comment_id SERIAL PRIMARY KEY,
    application_id INTEGER NOT NULL REFERENCES applications(application_id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
    comment_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы
CREATE INDEX IF NOT EXISTS idx_app_student ON applications(student_full_name);
CREATE INDEX IF NOT EXISTS idx_app_phone ON applications(phone);
CREATE INDEX IF NOT EXISTS idx_app_email ON applications(email);
CREATE INDEX IF NOT EXISTS idx_app_status ON applications(status_id);
CREATE INDEX IF NOT EXISTS idx_app_manager ON applications(manager_id);
CREATE INDEX IF NOT EXISTS idx_app_next_contact ON applications(next_contact_date);
CREATE INDEX IF NOT EXISTS idx_course_subject ON courses(subject);
CREATE INDEX IF NOT EXISTS idx_course_exam ON courses(exam_type);
