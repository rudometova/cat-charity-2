from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser, current_user
from app.crud.donation import donation_crud
from app.models.donation import Donation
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
    donation_data = donation_in.model_dump()
    donation_data['user_id'] = user.id

    new_donation = donation_crud.model(**donation_data)
    session.add(new_donation)
    await session.flush()

    await invest(session)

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
    return await donation_crud.get_multi(session)