from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.activity import ActivityRepository
from app.repositories.building import BuildingRepository
from app.repositories.organization import OrganizationRepository
from app.services.activity import ActivityCommandService, ActivityQueryService
from app.services.building import BuildingQueryService
from app.services.organization import OrganizationQueryService


def get_activity_repository(session: AsyncSession = Depends(get_session)) -> ActivityRepository:
    return ActivityRepository(session)


def get_building_repository(session: AsyncSession = Depends(get_session)) -> BuildingRepository:
    return BuildingRepository(session)


def get_organization_repository(session: AsyncSession = Depends(get_session)) -> OrganizationRepository:
    return OrganizationRepository(session)


def get_building_query_service(
    building_repository: BuildingRepository = Depends(get_building_repository),
) -> BuildingQueryService:
    return BuildingQueryService(building_repository)


def get_activity_query_service(
    activity_repository: ActivityRepository = Depends(get_activity_repository),
) -> ActivityQueryService:
    return ActivityQueryService(activity_repository)


def get_activity_command_service(
    activity_repository: ActivityRepository = Depends(get_activity_repository),
) -> ActivityCommandService:
    return ActivityCommandService(activity_repository)


def get_organization_query_service(
    organization_repository: OrganizationRepository = Depends(get_organization_repository),
    activity_repository: ActivityRepository = Depends(get_activity_repository),
) -> OrganizationQueryService:
    return OrganizationQueryService(organization_repository, activity_repository)
