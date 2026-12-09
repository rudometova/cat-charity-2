from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_user, current_superuser
from app.crud.donation import donation_crud
from app.models.user import User
from app.schemas.donation import (
    DonationCreate,
    DonationDB,
    DonationFullInfoDB,
)
from app.services.investment import invest

router = APIRouter()


@router.post(
    '/',
    response_model=DonationDB,
    summary='Создать пожертвование',
)
async def create_donation(
    donation_in: DonationCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    """Создает новое пожертвование и распределяет инвестиции."""
    # Преобразуем схему в словарь и добавляем user_id
    donation_data = donation_in.model_dump()
    donation_data['user_id'] = user.id
    
    # Создаем объект модели напрямую (чтобы не коммитить до invest)
    new_donation = donation_crud.model(**donation_data)
    session.add(new_donation)
    await session.flush()  # Получаем ID

    # Запускаем распределение инвестиций
    await invest(session)

    # Коммитим всё вместе
    await session.commit()
    await session.refresh(new_donation)

    return new_donation


@router.get(
    '/my',
    response_model=list[DonationDB],
    summary='Получить мои пожертвования',
)
async def get_my_donations(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    """Возвращает список пожертвований текущего пользователя."""
    # Используем фильтрацию по user_id
    from sqlalchemy import select
    from app.models.donation import Donation
    
    donations = await session.execute(
        select(Donation).where(Donation.user_id == user.id)
    )
    return donations.scalars().all()


@router.get(
    '/',
    response_model=list[DonationFullInfoDB],
    summary='Получить все пожертвования (только для суперюзера)',
    dependencies=[Depends(current_superuser)],
)
async def get_all_donations(
    session: AsyncSession = Depends(get_async_session),
):
    """Возвращает список всех пожертвований."""
    return await donation_crud.get_multi(session)