from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Activity


class ActivityRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, activity: Activity) -> None:
        self.session.add(activity)
        await self.session.flush()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()

    async def get_by_id(self, activity_id: int) -> Activity | None:
        return await self.session.get(Activity, activity_id)

    async def list_activities(self, limit: int, offset: int) -> tuple[list[Activity], int]:
        total = await self.session.scalar(select(func.count(Activity.id)))
        result = await self.session.execute(select(Activity).order_by(Activity.id).offset(offset).limit(limit))
        return list(result.scalars().all()), int(total or 0)

    async def get_descendant_ids(self, activity_id: int) -> list[int]:
        tree = select(Activity.id).where(Activity.id == activity_id).cte(name="activity_tree", recursive=True)
        children = select(Activity.id).where(Activity.parent_id == tree.c.id)
        tree = tree.union_all(children)
        result = await self.session.execute(select(tree.c.id))
        return [int(row[0]) for row in result.fetchall()]

    async def has_children(self, activity_id: int) -> bool:
        count = await self.session.scalar(select(func.count(Activity.id)).where(Activity.parent_id == activity_id))
        return bool(count and count > 0)
