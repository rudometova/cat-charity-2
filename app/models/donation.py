from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import AbstractBaseModel


class Donation(AbstractBaseModel, Base):
    """Модель пожертвования."""
    
    __tablename__ = 'donation'

    comment: Mapped[str | None] = mapped_column(
        Text, nullable=True,
    )