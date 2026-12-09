from fastapi import APIRouter
from app.core.user import fastapi_users, auth_backend
from app.schemas.user import UserCreate, UserRead

router = APIRouter()

# Эндпоинты для логина (не тестируются напрямую, но нужны для JWT)
router.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/jwt",
    tags=["auth"],
)
# Эндпоинт для регистрации (тест test_register ждёт POST /auth/register)
router.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    tags=["auth"],
)