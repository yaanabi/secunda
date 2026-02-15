from app.repositories.protocols import ActivityRepositoryProtocol, OrganizationRepositoryProtocol
from app.schemas.activity import ActivityOut
from app.schemas.building import BuildingOut
from app.schemas.common import PaginatedResponse
from app.schemas.organization import OrganizationDetailOut, OrganizationShortOut
from app.services.activity.filter import ActivityFilterService
from app.services.errors import NotFoundError, ValidationError


class OrganizationQueryService:
    def __init__(
        self,
        organization_repository: OrganizationRepositoryProtocol,
        activity_repository: ActivityRepositoryProtocol,
    ):
        self.organization_repository = organization_repository
        self.activity_filter_service = ActivityFilterService(activity_repository)

    async def get_organization(self, organization_id: int) -> OrganizationDetailOut:
        organization = await self.organization_repository.get_by_id(organization_id)
        if organization is None:
            raise NotFoundError("Organization not found")
        return OrganizationDetailOut(
            id=organization.id,
            name=organization.name,
            building=BuildingOut.model_validate(organization.building),
            phones=[phone.phone for phone in organization.phones],
            activities=[ActivityOut.model_validate(activity) for activity in organization.activities],
        )

    async def list_organizations(
        self,
        building_id: int | None,
        activity_id: int | None,
        include_children: bool,
        query: str | None,
        lat: float | None,
        lon: float | None,
        radius_m: float | None,
        min_lat: float | None,
        min_lon: float | None,
        max_lat: float | None,
        max_lon: float | None,
        limit: int,
        offset: int,
    ) -> PaginatedResponse[OrganizationShortOut]:
        self._validate_filters(
            activity_id=activity_id,
            include_children=include_children,
            query=query,
            lat=lat,
            lon=lon,
            radius_m=radius_m,
            min_lat=min_lat,
            min_lon=min_lon,
            max_lat=max_lat,
            max_lon=max_lon,
        )

        activity_ids: list[int] | None = None
        if activity_id is not None:
            activity_ids = await self.activity_filter_service.get_activity_ids_for_filter(
                activity_id=activity_id,
                include_children=include_children,
            )
            if not activity_ids:
                raise NotFoundError("Activity not found")

        organizations, total = await self.organization_repository.list_organizations(
            building_id=building_id,
            activity_ids=activity_ids,
            query=query,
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

        return PaginatedResponse[OrganizationShortOut](
            items=[self._to_short(organization) for organization in organizations],
            limit=limit,
            offset=offset,
            total=total,
        )

    def _validate_filters(
        self,
        activity_id: int | None,
        include_children: bool,
        query: str | None,
        lat: float | None,
        lon: float | None,
        radius_m: float | None,
        min_lat: float | None,
        min_lon: float | None,
        max_lat: float | None,
        max_lon: float | None,
    ) -> None:
        if include_children and activity_id is None:
            raise ValidationError("include_children requires activity_id")

        if query is not None and not query.strip():
            raise ValidationError("Query must not be empty")

        has_radius = lat is not None or lon is not None or radius_m is not None
        has_bbox = (
            min_lat is not None
            or min_lon is not None
            or max_lat is not None
            or max_lon is not None
        )

        if has_radius and has_bbox:
            raise ValidationError("Use either radius filter or area filter")

        if has_radius and (lat is None or lon is None or radius_m is None):
            raise ValidationError("lat, lon and radius_m are required together")

        if has_bbox and (min_lat is None or min_lon is None or max_lat is None or max_lon is None):
            raise ValidationError("min_lat, min_lon, max_lat and max_lon are required together")

        if has_bbox and (min_lat > max_lat or min_lon > max_lon):
            raise ValidationError("Invalid area bounds")

    def _to_short(self, organization) -> OrganizationShortOut:
        return OrganizationShortOut(
            id=organization.id,
            name=organization.name,
            building=BuildingOut.model_validate(organization.building),
            activities=[ActivityOut.model_validate(activity) for activity in organization.activities],
        )
