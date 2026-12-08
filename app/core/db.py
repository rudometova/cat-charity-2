from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# Создаём асинхронный движок на основе настроек
engine = create_async_engine(settings.database_url)

# Создаём генератор асинхронных сессий
AsyncSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Базовый класс для всех ORM-моделей."""
    pass


async def get_async_session():
    """Зависимость для получения асинхронной сессии БД."""
    async with AsyncSessionLocal() as session:
        yield session