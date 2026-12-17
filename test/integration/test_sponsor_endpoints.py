from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient
from sqlalchemy import select
from decimal import Decimal
from models import Sponsor
from create_test_entries import *
async def test_delete_sponsor(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    test_sponsor = await create_test_sponsor(db)
    response = await client.delete(f"/sponsor/{test_sponsor.sponsor_id}", headers={"x-api-key":api_key})
    assert response.status_code == 200
    query = select(Sponsor).where(
        Sponsor.sponsor_id == test_sponsor.sponsor_id
    )
    result = await db.execute(query)
    assert result.scalar_one_or_none() is None
async def test_delete_sponsor_not_found(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.delete("/sponsor/999999", headers={"x-api-key":api_key})
    assert response.status_code == 404
async def test_update_sponsor_budget(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    test_sponsor = await create_test_sponsor(db)
    response = await client.patch(
        f"/sponsor/{test_sponsor.sponsor_id}/budget",
        params={"budget": "200000.00"}, headers={"x-api-key":api_key}
    )
    assert response.status_code == 200
    assert Decimal(response.json()["budget"]) == Decimal("200000.00")
    query = select(Sponsor).where(
        Sponsor.sponsor_id == test_sponsor.sponsor_id
    )
    result = await db.execute(query)
    updated_sponsor = result.scalar_one()
    assert updated_sponsor.budget == Decimal("200000.00")
async def test_update_sponsor_budget_not_found(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.patch(
        "/sponsor/999999/budget",
        params={"budget": "200000.00"}, headers={"x-api-key":api_key}
    )
    assert response.status_code == 404
async def test_update_sponsor_budget_negative(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.patch(
        "/sponsor/1/budget",
        params={"budget": "-100.00"}, headers={"x-api-key":api_key}
    )
    assert response.status_code == 400
async def test_sponsor_orginizer_analytics(client: AsyncClient, db: AsyncSession):
    response = await client.get("/sponsor/analytics/orginizer")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    for org in data:
        assert "orginizer_id" in org
        assert "orginizer_name" in org
        assert "sponsor_count" in org
        assert "total_budget" in org
        assert "average_budget" in org
        assert org["sponsor_count"] >= 2
        assert float(org["total_budget"]) > 0
        assert float(org["average_budget"]) > 0
    budgets = [float(org["total_budget"]) for org in data]
    assert budgets == sorted(budgets, reverse=True)
async def test_sponsor_filter(client: AsyncClient):
    response = await client.get(
        "/sponsor/filter",
        params={"min_budget": "200000.00", "limit": 20}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    budgets = [float(sponsor["budget"]) for sponsor in data]
    for budget in budgets:
        assert budget >= 200000.00
    assert budgets == sorted(budgets, reverse=True)
async def test_sponsor_filter_limit(client: AsyncClient):
    response = await client.get(
        "/sponsor/filter",
        params={"min_budget": "0", "limit": 2}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 2
async def test_sponsor_filter_not_found(client: AsyncClient):
    response = await client.get(
        "/sponsor/filter",
        params={"min_budget": "999999999.00"}
    )
    assert response.status_code == 404
