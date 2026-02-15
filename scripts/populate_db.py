import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionLocal
from app.models import Activity, Building, Organization, OrganizationPhone
from app.repositories.activity import ActivityRepository
from app.services.activity import ActivityHierarchyService


async def seed_data(session: AsyncSession) -> dict[str, dict[str, int]]:
    existing = await session.scalar(select(Building.id).limit(1))
    if existing is not None:
        activities = (await session.execute(select(Activity))).scalars().all()
        organizations = (await session.execute(select(Organization))).scalars().all()
        buildings = (await session.execute(select(Building))).scalars().all()
        return {
            "activities": {item.name: item.id for item in activities},
            "organizations": {item.name: item.id for item in organizations},
            "buildings": {item.address: item.id for item in buildings},
        }

    building_rows = [
        Building(address="г. Москва, ул. Ленина 1, офис 3", latitude=55.755825, longitude=37.617298),
        Building(address="г. Москва, ул. Блюхера, 32/1", latitude=55.751244, longitude=37.618423),
        Building(address="г. Москва, пр-т Мира, 10", latitude=55.781500, longitude=37.633400),
        Building(address="г. Москва, ул. Тверская, 7", latitude=55.764700, longitude=37.605800),
        Building(address="г. Москва, Ленинградский проспект, 25", latitude=55.792600, longitude=37.543200),
    ]
    session.add_all(building_rows)
    await session.flush()

    building_map = {item.address: item for item in building_rows}

    activity_service = ActivityHierarchyService(ActivityRepository(session))
    activity_map: dict[str, Activity] = {}

    async def add_activity(name: str, parent_name: str | None = None) -> None:
        parent = activity_map.get(parent_name) if parent_name else None
        activity = Activity(name=name, level=1)
        await activity_service.set_parent(activity=activity, parent=parent)
        session.add(activity)
        await session.flush()
        activity_map[name] = activity

    await add_activity("Еда")
    await add_activity("Мясная продукция", "Еда")
    await add_activity("Молочная продукция", "Еда")
    await add_activity("Автомобили")
    await add_activity("Грузовые", "Автомобили")
    await add_activity("Легковые", "Автомобили")
    await add_activity("Запчасти", "Легковые")
    await add_activity("Аксессуары", "Легковые")

    organization_rows = [
        {
            "name": "ООО Рога и Копыта",
            "building": "г. Москва, ул. Ленина 1, офис 3",
            "phones": ["2-222-222", "3-333-333", "8-923-666-13-13"],
            "activities": ["Мясная продукция", "Молочная продукция"],
        },
        {
            "name": "Мясной Дом",
            "building": "г. Москва, ул. Блюхера, 32/1",
            "phones": ["8-900-100-10-10"],
            "activities": ["Мясная продукция"],
        },
        {
            "name": "Молочный Мир",
            "building": "г. Москва, пр-т Мира, 10",
            "phones": ["8-900-200-20-20"],
            "activities": ["Молочная продукция"],
        },
        {
            "name": "АвтоПарк",
            "building": "г. Москва, ул. Тверская, 7",
            "phones": ["8-900-300-30-30"],
            "activities": ["Легковые"],
        },
        {
            "name": "Трак Центр",
            "building": "г. Москва, Ленинградский проспект, 25",
            "phones": ["8-900-400-40-40"],
            "activities": ["Грузовые"],
        },
        {
            "name": "АвтоДеталь",
            "building": "г. Москва, ул. Блюхера, 32/1",
            "phones": ["8-900-500-50-50", "8-900-500-50-51"],
            "activities": ["Запчасти", "Аксессуары"],
        },
    ]

    organization_map: dict[str, Organization] = {}
    for row in organization_rows:
        org = Organization(
            name=row["name"],
            building=building_map[row["building"]],
            phones=[OrganizationPhone(phone=phone) for phone in row["phones"]],
            activities=[activity_map[name] for name in row["activities"]],
        )
        session.add(org)
        await session.flush()
        organization_map[row["name"]] = org

    await session.commit()

    return {
        "activities": {name: item.id for name, item in activity_map.items()},
        "organizations": {name: item.id for name, item in organization_map.items()},
        "buildings": {item.address: item.id for item in building_rows},
    }


async def main() -> None:
    async with SessionLocal() as session:
        await seed_data(session)


if __name__ == "__main__":
    asyncio.run(main())
