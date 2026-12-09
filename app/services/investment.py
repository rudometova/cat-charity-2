from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.charity_project import CharityProject
from app.models.donation import Donation


async def invest(session: AsyncSession) -> None:
    """
    Распределяет свободные пожертвования по открытым проектам.
    Вызывается после создания нового проекта или пожертвования.
    """
    # 1. Получаем все открытые проекты (не полностью инвестированные)
    projects = await session.execute(
        select(CharityProject)
        .where(CharityProject.fully_invested == False)  # noqa: E712
        .order_by(CharityProject.create_date)
    )
    projects = projects.scalars().all()

    # 2. Получаем все свободные пожертвования (есть остаток денег)
    donations = await session.execute(
        select(Donation)
        .where(Donation.fully_invested == False)  # noqa: E712
        .order_by(Donation.create_date)
    )
    donations = donations.scalars().all()

    # Если нет проектов или нет пожертвований — инвестировать нечего
    if not projects or not donations:
        return

    # 3. Распределяем средства
    project_idx = 0
    donation_idx = 0

    while project_idx < len(projects) and donation_idx < len(donations):
        project = projects[project_idx]
        donation = donations[donation_idx]

        # Сколько денег не хватает проекту до закрытия
        project_need = project.full_amount - project.invested_amount
        # Сколько денег осталось в пожертвовании
        donation_remain = donation.full_amount - donation.invested_amount

        # Вычисляем, сколько переводим в этот раз
        amount_to_invest = min(project_need, donation_remain)

        # Обновляем суммы
        project.invested_amount += amount_to_invest
        donation.invested_amount += amount_to_invest

        # Проверяем, закрылся ли проект
        if project.invested_amount >= project.full_amount:
            project.fully_invested = True
            project.close_date = datetime.now()
            project_idx += 1  # Переходим к следующему проекту

        # Проверяем, закончились ли деньги в пожертвовании
        if donation.invested_amount >= donation.full_amount:
            donation.fully_invested = True
            donation.close_date = datetime.now()
            donation_idx += 1  # Переходим к следующему пожертвованию

        # Сохраняем изменения в объектах (без commit, чтобы всё было в одной транзакции)
        session.add(project)
        session.add(donatiohu uyymu mm m nmn mnnmb тимм ап оооооооаопапо