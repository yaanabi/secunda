from fastapi import APIRouter, Depends, status

from app.api.v1.deps import LimitParam, OffsetParam
from app.api.v1.providers import get_activity_command_service, get_activity_query_service
from app.schemas.activity import ActivityCreate, ActivityOut
from app.schemas.common import PaginatedResponse
from app.services.activity import ActivityCommandService, ActivityQueryService

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get("", response_model=PaginatedResponse[ActivityOut])
async def list_activities(
    limit: LimitParam = 20,
    offset: OffsetParam = 0,
    service: ActivityQueryService = Depends(get_activity_query_service),
) -> PaginatedResponse[ActivityOut]:
    return await service.list_activities(limit=limit, offset=offset)


@router.get("/{activity_id}", response_model=ActivityOut)
async def get_activity(
    activity_id: int,
    service: ActivityQueryService = Depends(get_activity_query_service),
) -> ActivityOut:
    return await service.get_activity(activity_id)


@router.post("", response_model=ActivityOut, status_code=status.HTTP_201_CREATED)
async def create_activity(
    payload: ActivityCreate,
    service: ActivityCommandService = Depends(get_activity_command_service),
) -> ActivityOut:
    return await service.create_activity(name=payload.name, parent_id=payload.parent_id)
