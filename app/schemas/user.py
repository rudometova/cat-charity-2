from fastapi_users import schemas

# Готовые схемы из библиотеки
class UserRead(schemas.BaseUser[int]):
    pass

class UserCreate(schemas.BaseUserCreate):
    pass