import unittest
from unittest.mock import patch

from fastapi import HTTPException

import main


class TaskTests(unittest.IsolatedAsyncioTestCase):
    async def test_info(self):
        info = await main.welcome()
        self.assertEqual(info["api_author"], main.app.contact["name"])
        self.assertEqual(info["api_title"], main.app.title)

    async def test_list_and_id(self):
        data = await main.get_all_tasks()
        self.assertEqual(data["count"], len(data["tasks"]))
        for task in data["tasks"]:
            self.assertEqual(await main.get_task_by_id(task["id"]), task)

    async def test_filters(self):
        for quadrant in main.QUADRANTS:
            data = await main.get_tasks_by_quadrant(quadrant)
            self.assertEqual(data["count"], 1)
            self.assertEqual(data["tasks"][0]["quadrant"], quadrant)
        for status, ids in [("completed", [4]), ("pending", [1, 2, 3])]:
            data = await main.get_tasks_by_status(status)
            self.assertEqual([task["id"] for task in data["tasks"]], ids)
            self.assertEqual(data["count"], len(ids))

    async def test_stats(self):
        stats = await main.get_tasks_stats()
        self.assertEqual(stats["total_tasks"], 4)
        self.assertEqual(stats["by_quadrant"], {"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 1})
        self.assertEqual(stats["by_status"], {"completed": 1, "pending": 3})

    async def test_repeated_quadrant_and_empty_list(self):
        tasks = [{"quadrant": "Q2", "completed": True} for _ in range(2)]
        with patch.object(main, "tasks_db", tasks):
            for count in (2, 0):
                stats = await main.get_tasks_stats()
                self.assertEqual(stats["total_tasks"], count)
                self.assertEqual(stats["by_status"], {"completed": count, "pending": 0})
                self.assertEqual(stats["by_quadrant"], {"Q1": 0, "Q2": count, "Q3": 0, "Q4": 0})
                tasks.clear()

    async def test_search(self):
        for query, ids in [(" ПроЕКТ ", [1]), ("документацию", [1, 2]),
                           ("лекцию", [3]), ("нет совпадений", [])]:
            data = await main.search_tasks(query)
            self.assertEqual(data["query"], query.strip())
            self.assertEqual(data["count"], len(ids))
            self.assertEqual([task["id"] for task in data["tasks"]], ids)

    async def test_errors(self):
        for handler, value, code in [
            (main.get_task_by_id, 999, 404),
            (main.get_tasks_by_quadrant, "Q5", 400),
            (main.get_tasks_by_status, "done", 404),
            (main.search_tasks, "а", 422),
            (main.search_tasks, " а ", 422),
        ]:
            with self.subTest(value=value), self.assertRaises(HTTPException) as error:
                await handler(value)
            self.assertEqual(error.exception.status_code, code)
