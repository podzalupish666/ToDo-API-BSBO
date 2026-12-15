import unittest
from unittest.mock import patch

from fastapi import HTTPException

import main
from routers import stats, tasks as api
from schemas import TaskCreate, TaskUpdate


class TaskTests(unittest.IsolatedAsyncioTestCase):
    async def test_info(self):
        info = await main.welcome()
        self.assertEqual(info["api_author"], main.app.contact["name"])
        self.assertEqual(info["api_title"], main.app.title)

    async def test_list_and_id(self):
        data = await api.get_all_tasks()
        self.assertEqual(data["count"], len(data["tasks"]))
        for task in data["tasks"]:
            self.assertEqual(await api.get_task_by_id(task["id"]), task)

    async def test_filters(self):
        for quadrant in api.QUADRANTS:
            data = await api.get_tasks_by_quadrant(quadrant)
            self.assertEqual(data["count"], 1)
            self.assertEqual(data["tasks"][0]["quadrant"], quadrant)
        for status, ids in [("completed", [4]), ("pending", [1, 2, 3])]:
            data = await api.get_tasks_by_status(status)
            self.assertEqual([task["id"] for task in data["tasks"]], ids)
            self.assertEqual(data["count"], len(ids))

    async def test_stats(self):
        result = await stats.get_tasks_stats()
        self.assertEqual(result["total_tasks"], 4)
        self.assertEqual(result["by_quadrant"], {"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 1})
        self.assertEqual(result["by_status"], {"completed": 1, "pending": 3})

    async def test_repeated_quadrant_and_empty_list(self):
        tasks = [{"quadrant": "Q2", "completed": True} for _ in range(2)]
        with patch.object(stats, "tasks_db", tasks):
            for count in (2, 0):
                result = await stats.get_tasks_stats()
                self.assertEqual(result["total_tasks"], count)
                self.assertEqual(result["by_status"], {"completed": count, "pending": 0})
                self.assertEqual(result["by_quadrant"], {"Q1": 0, "Q2": count, "Q3": 0, "Q4": 0})
                tasks.clear()

    async def test_search(self):
        for query, ids in [(" ПроЕКТ ", [1]), ("документацию", [1, 2]),
                           ("лекцию", [3]), ("нет совпадений", [])]:
            data = await api.search_tasks(query)
            self.assertEqual(data["query"], query.strip())
            self.assertEqual(data["count"], len(ids))
            self.assertEqual([task["id"] for task in data["tasks"]], ids)

    async def test_errors(self):
        for handler, value, code in [
            (api.get_task_by_id, 999, 404),
            (api.get_tasks_by_quadrant, "Q5", 400),
            (api.get_tasks_by_status, "done", 404),
            (api.search_tasks, "а", 422),
            (api.search_tasks, " а ", 422),
        ]:
            with self.subTest(value=value), self.assertRaises(HTTPException) as error:
                await handler(value)
            self.assertEqual(error.exception.status_code, code)

    async def test_crud(self):
        with patch.object(api, "tasks_db", []):
            task = await api.create_task(TaskCreate(
                title="Тест", is_important=True, is_urgent=False))
            self.assertEqual(task["quadrant"], "Q2")
            await api.update_task(task["id"], TaskUpdate(is_urgent=True))
            self.assertEqual(task["quadrant"], "Q1")
            await api.complete_task(task["id"])
            self.assertIsNotNone(task["completed_at"])
            await api.delete_task(task["id"])
            self.assertEqual(api.tasks_db, [])
