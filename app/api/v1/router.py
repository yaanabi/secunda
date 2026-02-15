from fastapi import APIRouter, Depends

from app.api.v1.activities import router as activities_router
from app.api.v1.buildings import router as buildings_router
from app.api.v1.organizations import router as organizations_router
from app.core.security import require_api_key

api_router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_api_key)])
api_router.include_router(activities_router)
api_router.include_router(buildings_router)
api_router.include_router(organizations_router)
