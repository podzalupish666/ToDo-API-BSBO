from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import or_, select

from dependencies import CurrentUser, DB, Scope
from models import Task
from schemas import TaskCreate, TaskResponse, TaskUpdate
from utils import refresh_priority, today

router = APIRouter(prefix="/tasks", tags=["tasks"])


async def find_task(db, scope, task_id, *, lock=False):
    stmt = select(Task).where(scope, Task.id == task_id)
    task = await db.scalar(stmt.with_for_update() if lock else stmt)
    if task is None:
        raise HTTPException(404, "Задача не найдена")
    return task


async def filtered(db, scope, condition):
    stmt = select(Task).where(scope, condition).order_by(Task.id)
    return (await db.scalars(stmt)).all()


@router.get("", response_model=list[TaskResponse])
async def all_tasks(db: DB, scope: Scope):
    return await filtered(db, scope, True)


@router.get("/today", response_model=list[TaskResponse])
async def today_tasks(db: DB, scope: Scope):
    return await filtered(db, scope, Task.deadline_at == today())


@router.get("/quadrant/{quadrant}", response_model=list[TaskResponse])
async def by_quadrant(quadrant: str, db: DB, scope: Scope):
    if quadrant not in ("Q1", "Q2", "Q3", "Q4"):
        raise HTTPException(400, "Используйте Q1, Q2, Q3 или Q4")
    return await filtered(db, scope, Task.quadrant == quadrant)


@router.get("/status/{status}", response_model=list[TaskResponse])
async def by_status(status: str, db: DB, scope: Scope):
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Неизвестный статус")
    return await filtered(db, scope, Task.completed == (status == "completed"))


@router.get("/search", response_model=list[TaskResponse])
async def search(db: DB, scope: Scope, q: str = Query(min_length=2)):
    keyword = q.strip()
    if len(keyword) < 2:
        raise HTTPException(422, "Введите минимум два символа")
    matches = await filtered(db, scope, or_(
        Task.title.icontains(keyword, autoescape=True),
        Task.description.icontains(keyword, autoescape=True),
    ))
    if not matches:
        raise HTTPException(404, "Совпадений нет")
    return matches


@router.get("/{task_id}", response_model=TaskResponse)
async def by_id(task_id: int, db: DB, scope: Scope):
    return await find_task(db, scope, task_id)


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(data: TaskCreate, db: DB, user: CurrentUser):
    task = Task(**data.model_dump(), user_id=user.id)
    refresh_priority(task)
    db.add(task)
    await db.commit()
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, data: TaskUpdate, db: DB, scope: Scope):
    task = await find_task(db, scope, task_id, lock=True)
    previous = task.completed
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    if task.completed != previous:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        task.completed_at = now if task.completed else None
    refresh_priority(task)
    await db.commit()
    return task


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete(task_id: int, db: DB, scope: Scope):
    return await update_task(task_id, TaskUpdate(completed=True), db, scope)


@router.delete("/{task_id}")
async def delete_task(task_id: int, db: DB, scope: Scope):
    task = await find_task(db, scope, task_id, lock=True)
    await db.delete(task)
    await db.commit()
    return {"message": "Задача удалена", "id": task.id, "title": task.title}
