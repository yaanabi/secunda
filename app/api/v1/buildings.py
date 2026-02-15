from fastapi import APIRouter, Depends

from app.api.v1.deps import LimitParam, OffsetParam
from app.api.v1.providers import get_building_query_service
from app.schemas.building import BuildingOut
from app.schemas.common import PaginatedResponse
from app.services.building import BuildingQueryService

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.get("", response_model=PaginatedResponse[BuildingOut])
async def list_buildings(
    limit: LimitParam = 20,
    offset: OffsetParam = 0,
    service: BuildingQueryService = Depends(get_building_query_service),
) -> PaginatedResponse[BuildingOut]:
    return await service.list_buildings(limit=limit, offset=offset)
