from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import AbstractBaseModel


class Donation(AbstractBaseModel, Base):
    __tablename__ = 'donation'

    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Добавляем внешний ключ
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), nullable=False)

    user: Mapped['User'] = relationship('User')