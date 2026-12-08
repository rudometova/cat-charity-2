from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import AbstractBaseModel


class CharityProject(AbstractBaseModel, Base):
    """Модель целевого проекта."""
    
    __tablename__ = 'charityproject'

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False,
    )
    
    description: Mapped[str] = mapped_column(
        Text, nullable=False,
    )