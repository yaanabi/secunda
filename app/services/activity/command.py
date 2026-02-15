from sqlalchemy.exc import IntegrityError

from app.models import Activity
from app.repositories.protocols import ActivityRepositoryProtocol
from app.schemas.activity import ActivityOut
from app.services.activity.hierarchy import ActivityHierarchyError, ActivityHierarchyService
from app.services.errors import NotFoundError, ValidationError


class ActivityCommandService:
    def __init__(self, repository: ActivityRepositoryProtocol):
        self.repository = repository
        self.hierarchy_service = ActivityHierarchyService(repository)

    async def create_activity(self, name: str, parent_id: int | None) -> ActivityOut:
        clean_name = name.strip()
        if not clean_name:
            raise ValidationError("Activity name must not be empty")

        parent = None
        if parent_id is not None:
            parent = await self.repository.get_by_id(parent_id)
            if parent is None:
                raise NotFoundError("Parent activity not found")

        activity = Activity(name=clean_name, level=1)
        try:
            await self.hierarchy_service.set_parent(activity=activity, parent=parent)
            await self.repository.add(activity)
            await self.repository.commit()
        except ActivityHierarchyError as exc:
            await self.repository.rollback()
            raise ValidationError(str(exc)) from exc
        except IntegrityError as exc:
            await self.repository.rollback()
            raise ValidationError("Activity with this name already exists for the selected parent") from exc

        return ActivityOut.model_validate(activity)
