import os
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import jwt
from fastapi import HTTPException

# Изолированные тесты не требуют подключения к облаку.
with patch.dict(os.environ, {"DATABASE_URL": "postgresql+asyncpg://localhost/test",
                             "SECRET_KEY": "test-key-not-for-production-use-only"}):
    from dependencies import get_current_admin, get_current_user, visible_tasks
    from auth_utils import create_token, decode_token


class AccessTests(unittest.IsolatedAsyncioTestCase):
    async def test_roles(self):
        admin = SimpleNamespace(role="admin", id=1)
        user = SimpleNamespace(role="user", id=2)
        self.assertIs(await get_current_admin(admin), admin)
        with self.assertRaises(HTTPException) as error:
            await get_current_admin(user)
        self.assertEqual(error.exception.status_code, 403)
        self.assertIn("user_id", str(await visible_tasks(user)))
        self.assertEqual(str(await visible_tasks(admin)), "true")

    async def test_token_version(self):
        user = SimpleNamespace(id=12, token_version=0)
        db = AsyncMock()
        db.get.return_value = user
        token = create_token(user)
        self.assertIs(await get_current_user(db, token), user)
        user.token_version += 1
        with self.assertRaises(HTTPException) as error:
            await get_current_user(db, token)
        self.assertEqual(error.exception.status_code, 401)

    async def test_invalid_token(self):
        with self.assertRaises(jwt.InvalidTokenError):
            decode_token("invalid")
