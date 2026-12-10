from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column


class AbstractBaseModel:
    """Абстрактная база для общих полей CharityProject и Donation."""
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
        DateTime, default=datetime.now, nullable=False,
    )
    close_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True,
    )

    # Проверки CheckConstraint
    __table_args__ = (
        CheckConstraint('full_amount > 0', name='check_full_amount_positive'),
        CheckConstraint(
            'invested_amount >= 0 AND invested_amount <= full_amount',
            name='check_invested_amount_valid'
        ),
    )

    def __repr__(self) -> str:
        """Отладочное представление объекта."""
        return (
            f'<{self.__class__.__name__}(id={self.id}, '
            f'full_amount={self.full_amount}, '
            f'invested_amount={self.invested_amount})>'
        )