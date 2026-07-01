"""SQLAlchemy ORM модели."""
from sqlalchemy import (
    Column, Integer, String, Date, DateTime, ForeignKey,
    CheckConstraint, Index, Text, Boolean, Numeric
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Role(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String(50), unique=True, nullable=False)

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    login = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.role_id", ondelete="RESTRICT"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    role = relationship("Role", back_populates="users")
    managed_applications = relationship(
        "Application", back_populates="manager", foreign_keys="Application.manager_id"
    )
    comments = relationship("CommentHistory", back_populates="user")


class Source(Base):
    __tablename__ = "sources"

    source_id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(50), unique=True, nullable=False)

    applications = relationship("Application", back_populates="source")


class Status(Base):
    __tablename__ = "statuses"

    status_id = Column(Integer, primary_key=True, index=True)
    status_name = Column(String(50), unique=True, nullable=False)
    color_code = Column(String(7), nullable=False, default="#ffffff")
    sort_order = Column(Integer, default=0)

    applications = relationship("Application", back_populates="status")


class Course(Base):
    __tablename__ = "courses"

    course_id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String(150), nullable=False)
    subject = Column(String(50), nullable=False)
    exam_type = Column(String(10), nullable=False)  # ОГЭ или ЕГЭ
    grade = Column(Integer, nullable=False)
    format = Column(String(20), nullable=False)  # Онлайн, Очно, Смешанный
    price = Column(Numeric(10, 2), nullable=False)
    start_date = Column(Date, nullable=False)
    free_seats = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, default=True, nullable=False)

    __table_args__ = (
        CheckConstraint("grade IN (9, 10, 11)", name="check_course_grade"),
        CheckConstraint("price >= 0", name="check_course_price"),
        CheckConstraint("free_seats >= 0", name="check_course_free_seats"),
        Index("idx_course_subject", "subject"),
        Index("idx_course_exam_type", "exam_type"),
    )

    applications = relationship("Application", back_populates="course")


class Application(Base):
    __tablename__ = "applications"

    application_id = Column(Integer, primary_key=True, index=True)
    created_at = Column(Date, nullable=False, server_default=func.current_date())
    student_full_name = Column(String(150), nullable=False)
    grade = Column(Integer, nullable=False)
    parent_full_name = Column(String(150), nullable=True)
    phone = Column(String(20), nullable=False)
    email = Column(String(100), nullable=True)
    course_id = Column(Integer, ForeignKey("courses.course_id", ondelete="RESTRICT"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.source_id", ondelete="RESTRICT"), nullable=False)
    status_id = Column(Integer, ForeignKey("statuses.status_id", ondelete="RESTRICT"), nullable=False)
    manager_id = Column(Integer, ForeignKey("users.user_id", ondelete="SET NULL"), nullable=True)
    next_contact_date = Column(Date, nullable=False)
    comment = Column(Text, nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        CheckConstraint("grade IN (9, 10, 11)", name="check_app_grade"),
        CheckConstraint("phone <> ''", name="check_app_phone_not_empty"),
        Index("idx_app_student_name", "student_full_name"),
        Index("idx_app_phone", "phone"),
        Index("idx_app_email", "email"),
        Index("idx_app_status", "status_id"),
        Index("idx_app_manager", "manager_id"),
        Index("idx_app_next_contact", "next_contact_date"),
    )

    course = relationship("Course", back_populates="applications")
    source = relationship("Source", back_populates="applications")
    status = relationship("Status", back_populates="applications")
    manager = relationship("User", back_populates="managed_applications", foreign_keys=[manager_id])
    comments_history = relationship("CommentHistory", back_populates="application", cascade="all, delete-orphan")


class CommentHistory(Base):
    __tablename__ = "comments_history"

    comment_id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.application_id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="SET NULL"), nullable=True)
    comment_text = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    application = relationship("Application", back_populates="comments_history")
    user = relationship("User", back_populates="comments")
