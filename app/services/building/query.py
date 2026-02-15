from app.repositories.protocols import BuildingRepositoryProtocol
from app.schemas.building import BuildingOut
from app.schemas.common import PaginatedResponse


class BuildingQueryService:
    def __init__(self, repository: BuildingRepositoryProtocol):
        self.repository = repository

    async def list_buildings(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedResponse[BuildingOut]:
        buildings, total = await self.repository.list_buildings(limit=limit, offset=offset)
        return PaginatedResponse[BuildingOut](
            items=[BuildingOut.model_validate(building) for building in buildings],
            limit=limit,
            offset=offset,
            total=total,
        )
