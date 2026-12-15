from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import engine, init_db
from dependencies import DB
from routers import admin, auth, stats, tasks
from scheduler import start_scheduler, update_task_urgency


@asynccontextmanager
async def lifespan(app):
    await init_db()
    await update_task_urgency()
    scheduler = start_scheduler()
    try:
        yield
    finally:
        scheduler.shutdown(wait=False)
        await engine.dispose()


app = FastAPI(
    title="ToDo API", version="2.1.0", lifespan=lifespan,
    description="Задачи по матрице Эйзенхауэра с расчётом сроков",
    contact={"name": "Имеков Тамир Андреевич"},
)
API_PREFIX = "/api/v2"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(admin.router, prefix=API_PREFIX)
app.include_router(tasks.router, prefix=API_PREFIX)
app.include_router(stats.router, prefix=API_PREFIX)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    # Не возвращаем введённые пароли вместе с ошибками проверки.
    errors = [{k: err[k] for k in ("type", "loc", "msg")} for err in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.get("/")
async def info():
    return {"api_title": app.title, "api_version": app.version,
            "api_description": app.description, "api_author": app.contact["name"]}


@app.get("/health")
async def health(db: DB):
    try:
        await db.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError, TimeoutError):
        raise HTTPException(503, "Нет подключения к базе данных")
    return {"status": "healthy", "database": "connected"}
