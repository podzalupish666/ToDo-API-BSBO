from fastapi import APIRouter
from sqlalchemy import Date, cast, func, select

from dependencies import DB, Scope
from models import Task
from utils import today

router = APIRouter(prefix="/stats", tags=["statistics"])


@router.get("")
async def stats(db: DB, scope: Scope):
    quadrants = ("Q1", "Q2", "Q3", "Q4")
    stmt = select(
        func.count(Task.id),
        func.count().filter(Task.completed),
        *(func.count().filter(Task.quadrant == q) for q in quadrants),
    ).where(scope)
    total, completed, *counts = (await db.execute(stmt)).one()
    return {
        "total_tasks": total,
        "by_quadrant": dict(zip(quadrants, counts)),
        "by_status": {"completed": completed, "pending": total - completed},
    }


@router.get("/timing")
async def timing(db: DB, scope: Scope):
    finish = cast(Task.completed_at, Date)
    due = Task.deadline_at
    day = today()
    stmt = select(
        func.count().filter(Task.completed, finish <= due).label("completed_on_time"),
        func.count().filter(Task.completed, finish > due).label("completed_late"),
        func.count().filter(~Task.completed, due >= day).label("on_plan_pending"),
        func.count().filter(~Task.completed, due < day).label("overtime_pending"),
    ).select_from(Task).where(scope)
    return dict((await db.execute(stmt)).mappings().one())


@router.get("/deadlines")
async def deadlines(db: DB, scope: Scope):
    stmt = select(Task).where(scope, ~Task.completed).order_by(
        Task.deadline_at.nulls_last(), Task.id
    )
    return [
        {"title": t.title, "description": t.description, "created_at": t.created_at,
         "deadline_at": t.deadline_at, "days_until_deadline": t.days_until_deadline}
        for t in await db.scalars(stmt)
    ]
