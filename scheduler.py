from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from database import AsyncSessionLocal
from models import Task
from utils import refresh_priority


async def update_task_urgency():
    async with AsyncSessionLocal.begin() as db:
        tasks = await db.scalars(
            select(Task).where(Task.completed.is_(False)).with_for_update()
        )
        changed = 0
        for task in tasks:
            refresh_priority(task)
            changed += int(db.is_modified(task))
    print(f"Priority refresh: {changed} updated", flush=True)


def start_scheduler():
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(update_task_urgency, "cron", hour=9, minute=0,
                      id="update_urgency", coalesce=True, max_instances=1)
    scheduler.start()
    return scheduler
