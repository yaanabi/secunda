from fastapi import APIRouter, Depends, Query

from app.api.v1.deps import LimitParam, OffsetParam
from app.api.v1.providers import get_organization_query_service
from app.schemas.common import PaginatedResponse
from app.schemas.organization import OrganizationDetailOut, OrganizationShortOut
from app.services.organization import OrganizationQueryService

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("", response_model=PaginatedResponse[OrganizationShortOut])
async def list_organizations(
    building_id: int | None = Query(default=None, ge=1, description="Фильтр по идентификатору здания"),
    activity_id: int | None = Query(default=None, ge=1, description="Фильтр по идентификатору деятельности"),
    include_children: bool = Query(
        default=False,
        description="Включать организации по вложенным деятельностям при заданном activity_id",
    ),
    org_name: str | None = Query(default=None, description="Поиск по подстроке названия организации"),
    lat: float | None = Query(default=None, ge=-90, le=90, description="Широта точки для поиска по радиусу"),
    lon: float | None = Query(default=None, ge=-180, le=180, description="Долгота точки для поиска по радиусу"),
    radius_m: float | None = Query(default=None, gt=0, description="Радиус поиска в метрах"),
    min_lat: float | None = Query(default=None, ge=-90, le=90, description="Минимальная широта прямоугольной области"),
    min_lon: float | None = Query(default=None, ge=-180, le=180, description="Минимальная долгота прямоугольной области"),
    max_lat: float | None = Query(default=None, ge=-90, le=90, description="Максимальная широта прямоугольной области"),
    max_lon: float | None = Query(default=None, ge=-180, le=180, description="Максимальная долгота прямоугольной области"),
    limit: LimitParam = 20,
    offset: OffsetParam = 0,
    service: OrganizationQueryService = Depends(get_organization_query_service),
) -> PaginatedResponse[OrganizationShortOut]:
    return await service.list_organizations(
        building_id=building_id,
        activity_id=activity_id,
        include_children=include_children,
        query=org_name,
        lat=lat,
        lon=lon,
        radius_m=radius_m,
        min_lat=min_lat,
        min_lon=min_lon,
        max_lat=max_lat,
        max_lon=max_lon,
        limit=limit,
        offset=offset,
    )


@router.get("/{organization_id}", response_model=OrganizationDetailOut)
async def get_organization(
    organization_id: int,
    service: OrganizationQueryService = Depends(get_organization_query_service),
) -> OrganizationDetailOut:
    return await service.get_organization(organization_id)
