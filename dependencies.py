from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import true
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session
from auth_utils import decode_token
from models import Task, User, UserRole

DB = Annotated[AsyncSession, Depends(get_async_session)]
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v2/auth/login")


async def get_current_user(db: DB, token: str = Depends(oauth2)):
    invalid = HTTPException(401, "Войдите заново", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = decode_token(token)
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise invalid
    user = await db.get(User, user_id)
    if user is None or user.token_version != payload["version"]:
        raise invalid
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_admin(user: CurrentUser):
    if user.role != UserRole.ADMIN:
        raise HTTPException(403, "Требуются права администратора")
    return user


async def visible_tasks(user: CurrentUser):
    if user.role == UserRole.ADMIN:
        return true()
    return Task.user_id == user.id


Scope = Annotated[object, Depends(visible_tasks)]
