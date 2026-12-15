from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from dependencies import DB, get_current_admin
from models import Task, User
from schemas_auth import UserStats

router = APIRouter(prefix="/admin", tags=["admin"],
                   dependencies=[Depends(get_current_admin)])


@router.get("/users", response_model=list[UserStats])
async def list_users(db: DB):
    stmt = (
        select(User.id, User.nickname, User.email, User.role,
               func.count(Task.id).label("task_count"))
        .outerjoin(Task, Task.user_id == User.id)
        .group_by(User.id)
        .order_by(User.id)
    )
    return (await db.execute(stmt)).mappings().all()
