import unittest
from datetime import timedelta

from pydantic import ValidationError

from schemas import TaskCreate, TaskUpdate
from utils import days_left, priority, today


class TaskTests(unittest.TestCase):
    def test_deadlines(self):
        for days in [-1, 0, 2, 3, 4, 5]:
            deadline = today() + timedelta(days=days)
            self.assertEqual(days_left(deadline), days)
            self.assertEqual(priority(True, deadline), (days <= 3, "Q1" if days <= 3 else "Q2"))
            self.assertEqual(priority(False, deadline), (days <= 3, "Q3" if days <= 3 else "Q4"))

    def test_no_deadline(self):
        self.assertIsNone(days_left(None))
        self.assertEqual(priority(False, None), (False, "Q4"))

    def test_update(self):
        self.assertEqual(TaskUpdate(deadline_at=None).model_dump(exclude_unset=True),
                         {"deadline_at": None})
        with self.assertRaises(ValidationError):
            TaskUpdate(title=None)

    def test_invalid_input(self):
        for extra in ({"is_urgent": True}, {"deadline_at": "2026-02-31"}, {"user_id": 1}):
            with self.assertRaises(ValidationError):
                TaskCreate(title="Проверка", is_important=True, **extra)
