from app.repositories.protocols import ActivityRepositoryProtocol


class ActivityFilterService:
    def __init__(self, repository: ActivityRepositoryProtocol):
        self.repository = repository

    async def get_activity_ids_for_filter(
        self,
        activity_id: int,
        include_children: bool,
    ) -> list[int]:
        activity = await self.repository.get_by_id(activity_id)
        if activity is None:
            return []
        if include_children:
            return await self.repository.get_descendant_ids(activity_id)
        return [activity_id]
