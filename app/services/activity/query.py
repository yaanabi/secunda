from app.repositories.protocols import ActivityRepositoryProtocol
from app.schemas.activity import ActivityOut
from app.schemas.common import PaginatedResponse
from app.services.errors import NotFoundError


class ActivityQueryService:
    def __init__(self, repository: ActivityRepositoryProtocol):
        self.repository = repository

    async def list_activities(self, limit: int, offset: int) -> PaginatedResponse[ActivityOut]:
        activities, total = await self.repository.list_activities(limit=limit, offset=offset)
        return PaginatedResponse[ActivityOut](
            items=[ActivityOut.model_validate(activity) for activity in activities],
            limit=limit,
            offset=offset,
            total=total,
        )

    async def get_activity(self, activity_id: int) -> ActivityOut:
        activity = await self.repository.get_by_id(activity_id)
        if activity is None:
            raise NotFoundError("Activity not found")
        return ActivityOut.model_validate(activity)
