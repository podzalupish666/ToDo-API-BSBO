from typing import Annotated

from fastapi import Depends
from sqlalchemy import true
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session

DB = Annotated[AsyncSession, Depends(get_async_session)]


async def visible_tasks():
    return true()


Scope = Annotated[object, Depends(visible_tasks)]
