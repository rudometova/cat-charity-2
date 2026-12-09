from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import check_charity_project_exists, check_name_duplicate
from app.core.db import get_async_session
from app.core.user import current_superuser
from app.crud.charity_project import charity_project_crud
from app.models.charity_project import CharityProject  # <-- Добавлен этот импорт
from app.schemas.charity_project import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services.investment import invest

router = APIRouter()


@router.get(
    '/',
    response_model=list[CharityProjectDB],
    response_model_exclude_none=True,
    summary='Получить список всех проектов',
)
async def get_all_charity_projects(
    session: AsyncSession = Depends(get_async_session),
):
    """Возвращает список всех целевых проектов."""
    return await charity_project_crud.get_multi(session)


@router.post(
    '/',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Создать новый проект',
    dependencies=[Depends(current_superuser)],
)
async def create_charity_project(
    project_in: CharityProjectCreate,
    session: AsyncSession = Depends(get_async_session),
):
    """Создает новый целевой проект и распределяет свободные инвестиции."""
    await check_name_duplicate(project_in.name, session)

    # Создаём проект (но не коммитим пока)
    new_project_data = project_in.model_dump()
    new_project = CharityProject(**new_project_data)
    session.add(new_project)
    await session.flush()  # Отправляем в БД, чтобы получить ID, но не коммитим

    # Запускаем распределение инвестиций
    await invest(session)

    # Теперь коммитим всё вместе (создание проекта + инвестиции)
    await session.commit()
    await session.refresh(new_project)  # Обновляем объект из БД

    return new_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Обновить проект',
    dependencies=[Depends(current_superuser)],
)
async def update_charity_project(
    project_id: int,
    obj_in: CharityProjectUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    """Обновляет проект. Закрытый проект или проект с инвестициями нельзя редактировать так, чтобы сумма стала меньше вложенной."""
    project = await check_charity_project_exists(project_id, session)

    if project.fully_invested:
        raise HTTPException(
            status_code=400,
            detail='Закрытый проект нельзя редактировать!',
        )

    if obj_in.name is not None:
        await check_name_duplicate(obj_in.name, session)

    # Проверка: нельзя установить требуемую сумму меньше уже вложенной
    if obj_in.full_amount is not None:
        if obj_in.full_amount < project.invested_amount:
            raise HTTPException(
                status_code=400,
                detail='Нельзя установить требуемую сумму меньше уже вложенной суммы.',
            )
        
        # Если сумма стала равна вложенной — закрываем проект
        if obj_in.full_amount == project.invested_amount:
            project.fully_invested = True
            project.close_date = datetime.now()

    updated_project = await charity_project_crud.update(project, obj_in, session)
    return updated_project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Удалить проект',
    dependencies=[Depends(current_superuser)],
)
async def delete_charity_project(
    project_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    """Удаляет проект. Нельзя удалить проект, в который уже были инвестированы средства."""
    project = await check_charity_project_exists(project_id, session)

    if project.invested_amount > 0:
        raise HTTPException(
            status_code=400,
            detail='В проект были внесены средства, не подлежит удалению!',
        )

    return await charity_project_crud.remove(project, session)