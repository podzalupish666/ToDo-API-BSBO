from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Response

from database import QUADRANTS, STATUSES, tasks_db
from schemas import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


def quadrant_for(task: dict) -> str:
    if task["is_important"]:
        return "Q1" if task["is_urgent"] else "Q2"
    return "Q3" if task["is_urgent"] else "Q4"


@router.get("", summary="Все задачи")
async def get_all_tasks() -> dict:
    return {"count": len(tasks_db), "tasks": tasks_db}


@router.get("/quadrant/{quadrant}", summary="Задачи по квадранту")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in QUADRANTS:
        raise HTTPException(400, "Неверный квадрант. Используйте: Q1, Q2, Q3, Q4")

    tasks = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(tasks), "tasks": tasks}


@router.get("/status/{status}", summary="Задачи по статусу")
async def get_tasks_by_status(status: str) -> dict:
    if status not in STATUSES:
        raise HTTPException(404, "Статус не найден. Используйте: completed, pending")

    tasks = [task for task in tasks_db if task["completed"] == STATUSES[status]]
    return {"status": status, "count": len(tasks), "tasks": tasks}


@router.get("/search", summary="Поиск по названию или описанию")
async def search_tasks(q: str = Query(description="Минимум два символа")) -> dict:
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(422, "Введите минимум два символа без пробелов по краям")

    keyword = query.casefold()
    tasks = [
        task for task in tasks_db
        if keyword in task["title"].casefold()
        or keyword in (task["description"] or "").casefold()
    ]
    return {"query": query, "count": len(tasks), "tasks": tasks}


# Поиск объявлен до маршрута с ID.
@router.get("/{task_id}", response_model=TaskResponse, summary="Задача по ID")
async def get_task_by_id(task_id: int) -> dict:
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(404, "Задача не найдена")



@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(task: TaskCreate) -> dict:
    data = task.model_dump()
    data.update(
        id=max((t["id"] for t in tasks_db), default=0) + 1,
        quadrant=quadrant_for(data), completed=False,
        created_at=datetime.now(), completed_at=None,
    )
    tasks_db.append(data)
    return data


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, changes: TaskUpdate) -> dict:
    task = await get_task_by_id(task_id)
    previous = task["completed"]
    task.update(changes.model_dump(exclude_unset=True))
    task["quadrant"] = quadrant_for(task)
    if task["completed"] != previous:
        task["completed_at"] = datetime.now() if task["completed"] else None
    return task


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(task_id: int) -> dict:
    return await update_task(task_id, TaskUpdate(completed=True))


@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int) -> Response:
    tasks_db.remove(await get_task_by_id(task_id))
    return Response(status_code=204)
