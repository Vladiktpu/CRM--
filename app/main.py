"""Точка входа FastAPI приложения."""
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os

from app.database import engine, Base
from app.routers import auth, applications, courses, users, dictionaries

# Создание таблиц (если не существуют)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Юмакс CRM",
    description="CRM-система для образовательного центра Юмакс",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(auth.router)
app.include_router(applications.router)
app.include_router(courses.router)
app.include_router(users.router)
app.include_router(dictionaries.router)

# Раздача статики frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/", response_class=HTMLResponse)
def root():
    """Редирект на login."""
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/login", response_class=HTMLResponse)
def login_page():
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/applications", response_class=HTMLResponse)
def applications_page():
    return FileResponse(os.path.join(frontend_path, "applications.html"))


@app.get("/courses", response_class=HTMLResponse)
def courses_page():
    return FileResponse(os.path.join(frontend_path, "courses.html"))


@app.get("/users", response_class=HTMLResponse)
def users_page():
    return FileResponse(os.path.join(frontend_path, "users.html"))


@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка сервера"}
    )
