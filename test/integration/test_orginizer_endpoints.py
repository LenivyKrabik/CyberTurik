from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient
from sqlalchemy import select
from models import Orginizer, Tournament
from create_test_entries import *
async def test_get_all_orginizers(client: AsyncClient):
    response = await client.get("/orginizers/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    for org in data:
        assert "orginizer_id" in org
        assert "orginizer_name" in org
async def test_get_orginizer_by_name(client: AsyncClient, db: AsyncSession):
    test_org = await create_test_orginizer(db)
    response = await client.get(
        f"/orginizers/{test_org.orginizer_name}"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["orginizer_id"] == test_org.orginizer_id
    assert data["orginizer_name"] == test_org.orginizer_name
async def test_get_orginizer_by_name_not_found(client: AsyncClient):
    response = await client.get("/orginizers/Grisha")
    assert response.status_code == 404
async def test_get_last_orginizer_activity(client: AsyncClient, db: AsyncSession):
    query = select(Orginizer.orginizer_name).join(
        Tournament,
        Orginizer.orginizer_id == Tournament.orginizer_id
    ).order_by(
        Tournament.start_date.desc()
    ).limit(1)
    result = await db.execute(query)
    org_name = result.scalar_one()
    response = await client.get(
        f"/orginizers/{org_name}/last_active"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["orginizer_name"] == org_name
    assert data["start_date"] is not None
async def test_get_last_orginizer_activity_not_found(client: AsyncClient):
    response = await client.get(
        "/orginizers/Grisha/last_active"
    )
    assert response.status_code == 404
async def test_create_orginizer(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    data = {
        "orginizer_name": "New Test Orginizer"
    }
    response = await client.post(
        "/orginizers/",
        json=data,
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    query = select(Orginizer).where(
        Orginizer.orginizer_name == "New Test Orginizer"
    )
    result = await db.execute(query)
    new_org = result.scalar_one_or_none()
    assert new_org is not None
    assert new_org.orginizer_name == "New Test Orginizer"