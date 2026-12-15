import asyncio

from sqlalchemy import func, select, text

from database import engine
from models import Task


async def check():
    try:
        async with engine.connect() as conn:
            print("PostgreSQL / Supabase   |   TLS   |   Transaction pooler")
            print("SELECT 1 =", await conn.scalar(text("SELECT 1")))
            total = await conn.scalar(select(func.count()).select_from(Task))
            print("todo_practice.tasks =", total)
            rows = await conn.execute(
                select(Task.quadrant, func.count()).group_by(Task.quadrant)
                .order_by(Task.quadrant)
            )
            for quadrant, count in rows:
                print(quadrant, count)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(check())
