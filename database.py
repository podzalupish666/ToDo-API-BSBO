import os
import ssl
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from models import Base

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
url = os.environ["DATABASE_URL"]
tls = ssl.create_default_context(cafile=ROOT / "prod-ca-2021.crt")
engine = create_async_engine(
    url,
    poolclass=NullPool,
    hide_parameters=True,
    connect_args={
        "ssl": tls,
        "statement_cache_size": 0,
        "prepared_statement_cache_size": 0,
        "timeout": 15,
    },
)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session():
    async with AsyncSessionLocal() as session:
        yield session
