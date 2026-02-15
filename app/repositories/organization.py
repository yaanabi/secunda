import math

from sqlalchemy import Float, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Building, Organization, organization_activities

METERS_PER_DEGREE = 111_320
MIN_ABS_COS_LATITUDE = 1e-6


class OrganizationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, organization_id: int) -> Organization | None:
        result = await self.session.execute(
            select(Organization)
            .where(Organization.id == organization_id)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities),
            )
        )
        return result.scalar_one_or_none()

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
    ) -> tuple[list[Organization], int]:
        stmt, count_stmt = self._base_statements()

        if self._needs_building_join(lat, lon, radius_m, min_lat, min_lon, max_lat, max_lon):
            stmt = stmt.join(Building, Building.id == Organization.building_id)
            count_stmt = count_stmt.join(Building, Building.id == Organization.building_id)

        conditions = []
        activity_condition = self._activity_condition(activity_ids)
        if activity_condition is not None:
            conditions.append(activity_condition)
        if building_id is not None:
            conditions.append(Organization.building_id == building_id)
        name_condition = self._name_condition(query)
        if name_condition is not None:
            conditions.append(name_condition)

        radius_conditions, distance_expr = self._radius_conditions(lat, lon, radius_m)
        conditions.extend(radius_conditions)
        conditions.extend(self._area_conditions(min_lat, min_lon, max_lat, max_lon))

        if conditions:
            stmt = stmt.where(*conditions)
            count_stmt = count_stmt.where(*conditions)

        total = await self.session.scalar(count_stmt)
        stmt = self._apply_ordering(stmt, distance_expr).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all()), int(total or 0)

    def _base_statements(self):
        stmt = select(Organization).options(
            selectinload(Organization.building),
            selectinload(Organization.activities),
        )
        count_stmt = select(func.count(Organization.id)).select_from(Organization)
        return stmt, count_stmt

    def _needs_building_join(
        self,
        lat: float | None,
        lon: float | None,
        radius_m: float | None,
        min_lat: float | None,
        min_lon: float | None,
        max_lat: float | None,
        max_lon: float | None,
    ) -> bool:
        return (
            lat is not None
            or lon is not None
            or radius_m is not None
            or min_lat is not None
            or min_lon is not None
            or max_lat is not None
            or max_lon is not None
        )

    def _activity_condition(self, activity_ids: list[int] | None):
        if activity_ids is None:
            return None
        return (
            select(1)
            .select_from(organization_activities)
            .where(
                organization_activities.c.organization_id == Organization.id,
                organization_activities.c.activity_id.in_(activity_ids),
            )
            .exists()
        )

    def _name_condition(self, query: str | None):
        if query is None:
            return None
        pattern = f"%{query.strip().lower()}%"
        return func.lower(Organization.name).like(pattern)

    def _radius_conditions(
        self,
        lat: float | None,
        lon: float | None,
        radius_m: float | None,
    ):
        if lat is None or lon is None or radius_m is None:
            return [], None
        building_lat = cast(Building.latitude, Float)
        building_lon = cast(Building.longitude, Float)
        cos_lat = math.cos(math.radians(lat))
        if abs(cos_lat) < MIN_ABS_COS_LATITUDE:
            cos_lat = MIN_ABS_COS_LATITUDE
        lat_delta = radius_m / METERS_PER_DEGREE
        lon_delta = radius_m / (METERS_PER_DEGREE * abs(cos_lat))
        distance_expr = METERS_PER_DEGREE * func.sqrt(
            func.power(building_lat - lat, 2)
            + func.power((building_lon - lon) * func.cos(func.radians(lat)), 2)
        )
        conditions = [
            building_lat >= lat - lat_delta,
            building_lat <= lat + lat_delta,
            building_lon >= lon - lon_delta,
            building_lon <= lon + lon_delta,
            distance_expr <= radius_m,
        ]
        return conditions, distance_expr

    def _area_conditions(
        self,
        min_lat: float | None,
        min_lon: float | None,
        max_lat: float | None,
        max_lon: float | None,
    ) -> list:
        if min_lat is None or min_lon is None or max_lat is None or max_lon is None:
            return []
        building_lat = cast(Building.latitude, Float)
        building_lon = cast(Building.longitude, Float)
        return [
            building_lat >= min_lat,
            building_lat <= max_lat,
            building_lon >= min_lon,
            building_lon <= max_lon,
        ]

    def _apply_ordering(self, stmt, distance_expr):
        if distance_expr is not None:
            return stmt.order_by(distance_expr.asc(), Organization.id.asc())
        return stmt.order_by(Organization.id.asc())
