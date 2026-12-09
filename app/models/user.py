from fastapi_users.db import SQLAlchemyBaseUserTable
from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class User(SQLAlchemyBaseUserTable[int], Base):
    __tablename__ = "user"
    # Переопределяем id как Integer (по умолчанию в библиотеке UUID)
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )