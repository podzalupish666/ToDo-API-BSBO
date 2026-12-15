from fastapi import APIRouter

from database import QUADRANTS, STATUSES, tasks_db

router = APIRouter(prefix="/stats", tags=["statistics"])


@router.get("", summary="Статистика по квадрантам и статусам")
async def get_tasks_stats() -> dict:
    by_quadrant = dict.fromkeys(QUADRANTS, 0)
    by_status = dict.fromkeys(STATUSES, 0)
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        status = "completed" if task["completed"] else "pending"
        by_status[status] += 1

    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }
