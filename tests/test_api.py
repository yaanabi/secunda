import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models import Activity
from app.repositories.activity import ActivityRepository
from app.services.activity import ActivityHierarchyError, ActivityHierarchyService

ORG_RKI = "ООО Рога и Копыта"
ADDR_BLU = "г. Москва, ул. Блюхера, 32/1"
ACT_MILK = "Молочная продукция"
ACT_FOOD = "Еда"


@pytest.mark.asyncio
async def test_requires_api_key(client: AsyncClient):
    response = await client.get("/api/v1/buildings")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_activities(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get("/api/v1/activities", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 8
    assert len(data["items"]) > 0


@pytest.mark.asyncio
async def test_get_activity_by_id(
    client: AsyncClient,
    auth_headers: dict[str, str],
    seeded_ids: dict[str, dict[str, int]],
):
    activity_id = seeded_ids["activities"][ACT_FOOD]
    response = await client.get(f"/api/v1/activities/{activity_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == activity_id
    assert data["name"] == ACT_FOOD


@pytest.mark.asyncio
async def test_create_activity_depth_limit_via_api(client: AsyncClient, auth_headers: dict[str, str]):
    response_1 = await client.post("/api/v1/activities", json={"name": "API L1"}, headers=auth_headers)
    assert response_1.status_code == 201
    l1 = response_1.json()["id"]

    response_2 = await client.post(
        "/api/v1/activities",
        json={"name": "API L2", "parent_id": l1},
        headers=auth_headers,
    )
    assert response_2.status_code == 201
    l2 = response_2.json()["id"]

    response_3 = await client.post(
        "/api/v1/activities",
        json={"name": "API L3", "parent_id": l2},
        headers=auth_headers,
    )
    assert response_3.status_code == 201
    l3 = response_3.json()["id"]

    response_4 = await client.post(
        "/api/v1/activities",
        json={"name": "API L4", "parent_id": l3},
        headers=auth_headers,
    )
    assert response_4.status_code == 422


@pytest.mark.asyncio
async def test_list_buildings(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get("/api/v1/buildings", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 5
    assert len(data["items"]) > 0


@pytest.mark.asyncio
async def test_get_organization_by_id(
    client: AsyncClient,
    auth_headers: dict[str, str],
    seeded_ids: dict[str, dict[str, int]],
):
    organization_id = seeded_ids["organizations"][ORG_RKI]
    response = await client.get(f"/api/v1/organizations/{organization_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == ORG_RKI
    assert len(data["phones"]) >= 2


@pytest.mark.asyncio
async def test_list_organizations_by_building(
    client: AsyncClient,
    auth_headers: dict[str, str],
    seeded_ids: dict[str, dict[str, int]],
):
    building_id = seeded_ids["buildings"][ADDR_BLU]
    response = await client.get("/api/v1/organizations", params={"building_id": building_id}, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_organizations_by_activity_exact(
    client: AsyncClient,
    auth_headers: dict[str, str],
    seeded_ids: dict[str, dict[str, int]],
):
    activity_id = seeded_ids["activities"][ACT_MILK]
    response = await client.get("/api/v1/organizations", params={"activity_id": activity_id}, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_organizations_by_activity_with_children(
    client: AsyncClient,
    auth_headers: dict[str, str],
    seeded_ids: dict[str, dict[str, int]],
):
    activity_id = seeded_ids["activities"][ACT_FOOD]
    response = await client.get(
        "/api/v1/organizations",
        params={"activity_id": activity_id, "include_children": "true"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 3


@pytest.mark.asyncio
async def test_search_organizations_by_name(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get(
        "/api/v1/organizations",
        params={"org_name": "копыта"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_search_organizations_nearby(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get(
        "/api/v1/organizations",
        params={"lat": 55.7558, "lon": 37.6173, "radius_m": 1000},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_search_organizations_in_area(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get(
        "/api/v1/organizations",
        params={"min_lat": 55.74, "min_lon": 37.54, "max_lat": 55.80, "max_lon": 37.64},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_pagination(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get(
        "/api/v1/buildings",
        params={"limit": 2, "offset": 1},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["limit"] == 2
    assert data["offset"] == 1
    assert len(data["items"]) <= 2


@pytest.mark.asyncio
async def test_include_children_requires_activity(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get(
        "/api/v1/organizations",
        params={"include_children": "true"},
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_radius_and_area_mutually_exclusive(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.get(
        "/api/v1/organizations",
        params={
            "lat": 55.7558,
            "lon": 37.6173,
            "radius_m": 1000,
            "min_lat": 55.74,
            "min_lon": 37.54,
            "max_lat": 55.80,
            "max_lon": 37.64,
        },
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_activity_depth_limit(session_maker: async_sessionmaker[AsyncSession]):
    async with session_maker() as session:
        service = ActivityHierarchyService(ActivityRepository(session))

        level_1 = Activity(name="L1", level=1)
        await service.set_parent(activity=level_1, parent=None)
        session.add(level_1)
        await session.flush()

        level_2 = Activity(name="L2", level=1)
        await service.set_parent(activity=level_2, parent=level_1)
        session.add(level_2)
        await session.flush()

        level_3 = Activity(name="L3", level=1)
        await service.set_parent(activity=level_3, parent=level_2)
        session.add(level_3)
        await session.flush()

        level_4 = Activity(name="L4", level=1)
        with pytest.raises(ActivityHierarchyError):
            await service.set_parent(activity=level_4, parent=level_3)
