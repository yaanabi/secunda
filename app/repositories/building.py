from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Building


class BuildingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_buildings(self, limit: int, offset: int) -> tuple[list[Building], int]:
        total = await self.session.scalar(select(func.count(Building.id)))
        result = await self.session.execute(select(Building).order_by(Building.id).offset(offset).limit(limit))
        return list(result.scalars().all()), int(total or 0)
