from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column


class AbstractBaseModel:
    """Абстрактная база для общих полей CharityProject и Donation."""
    
    # Этот атрибут говорит SQLAlchemy: "Не создавай для этого класса таблицу"
    __abstract__ = True

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    
    full_amount: Mapped[int] = mapped_column(
        Integer, nullable=False,
    )
    
    invested_amount: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False,
    )
    
    fully_invested: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False,
    )
    
    create_date: Mapped[datetime] = mapped_column(
        # Важно: передаём функцию datetime.now, а не её вызов datetime.now()!
        DateTime, default=datetime.now, nullable=False,
    )
    
    close_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True,
    )