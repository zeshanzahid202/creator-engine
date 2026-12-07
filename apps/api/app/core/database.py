import os
from typing import AsyncGenerator
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config.settings import settings
from app.core.logging import logger

# Ensure storage directory exists for sqlite
if "sqlite" in settings.DATABASE_URL:
    os.makedirs("./storage", exist_ok=True)

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG and False,
    future=True
)

if "sqlite" in settings.DATABASE_URL:
    @event.listens_for(engine.sync_engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

async def init_db():
    import app.models  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        if "sqlite" in str(engine.url):
            res = await conn.execute(text("PRAGMA table_info(profiles)"))
            cols = {row[1] for row in res.fetchall()}
            if "password_hash" not in cols:
                await conn.execute(text("ALTER TABLE profiles ADD COLUMN password_hash VARCHAR(512)"))
            if "is_active" not in cols:
                await conn.execute(text("ALTER TABLE profiles ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1"))
    logger.info("Database schema initialized and verified.")
