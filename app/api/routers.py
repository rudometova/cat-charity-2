from fastapi import APIRouter
# Импортируем роутеры (пока только auth)
from app.api.endpoints import auth

main_router = APIRouter()
main_router.include_router(auth.router, prefix="/auth", tags=["auth"])
# Позже добавим сюда charity_project и donation