from fastapi import APIRouter
from app.api.endpoints import auth, charity_project, donation

main_router = APIRouter()
main_router.include_router(auth.router, prefix="/auth", tags=["auth"])
main_router.include_router(
    charity_project.router,
    prefix="/charity_project",
    tags=["charity_projects"],
)
main_router.include_router(
    donation.router,
    prefix="/donation",
    tags=["donations"],
)