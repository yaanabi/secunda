from typing import Protocol

from app.models import Activity, Building, Organization


class ActivityRepositoryProtocol(Protocol):
    async def get_by_id(self, activity_id: int) -> Activity | None: ...

    async def list_activities(self, limit: int, offset: int) -> tuple[list[Activity], int]: ...

    async def get_descendant_ids(self, activity_id: int) -> list[int]: ...

    async def has_children(self, activity_id: int) -> bool: ...

    async def add(self, activity: Activity) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...


class BuildingRepositoryProtocol(Protocol):
    async def list_buildings(self, limit: int, offset: int) -> tuple[list[Building], int]: ...


class OrganizationRepositoryProtocol(Protocol):
    async def get_by_id(self, organization_id: int) -> Organization | None: ...

    async def list_organizations(
        self,
        building_id: int | None,
        activity_ids: list[int] | None,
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
    ) -> tuple[list[Organization], int]: ...
