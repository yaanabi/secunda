from app.models import Activity
from app.repositories.protocols import ActivityRepositoryProtocol


class ActivityHierarchyError(ValueError):
    pass


class ActivityHierarchyService:
    def __init__(self, repository: ActivityRepositoryProtocol):
        self.repository = repository

    async def set_parent(
        self,
        activity: Activity,
        parent: Activity | None,
    ) -> None:
        if parent is None:
            if activity.id is not None and activity.parent_id is not None:
                has_children = await self.repository.has_children(activity.id)
                if has_children:
                    raise ActivityHierarchyError("Cannot move activity with children")
            activity.parent_id = None
            activity.level = 1
            return
        if parent.level >= 3:
            raise ActivityHierarchyError("Activity nesting cannot exceed 3 levels")
        if activity.id is not None and parent.id is not None:
            descendants = await self.repository.get_descendant_ids(activity.id)
            if parent.id in descendants:
                raise ActivityHierarchyError("Activity cycle is not allowed")
        if activity.id is not None and activity.parent_id != parent.id:
            has_children = await self.repository.has_children(activity.id)
            if has_children:
                raise ActivityHierarchyError("Cannot move activity with children")
        activity.parent_id = parent.id
        activity.level = parent.level + 1
        if activity.level > 3:
            raise ActivityHierarchyError("Activity nesting cannot exceed 3 levels")
