from datetime import datetime, timedelta, timezone
from decimal import Decimal

from httpx import AsyncClient
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.Sponsor import Sponsor
from models.Tournament import Tournament, TournamentStatus
from test.create_test_entries import create_test_game, create_test_orginizer


async def test_financial_analytics(client: AsyncClient, db: AsyncSession):
    # Очищаємо існуючі турніри (спонсори/призи/учасники видаляються каскадом),
    # щоб тест не залежав від mock_data або стану БД
    await db.execute(delete(Tournament))
    await db.flush()

    game1 = await create_test_game(db, "Analytics Game Top", "FPS")
    game2 = await create_test_game(db, "Analytics Game Second", "MOBA")
    org = await create_test_orginizer(db, "Analytics Org")

    t1 = Tournament(
        game_id=game1.game_id,
        orginizer_id=org.orginizer_id,
        tournament_name="Analytics Cup 1",
        start_date=datetime.now(timezone.utc) - timedelta(days=5),
        status=TournamentStatus.DONE,
    )
    t2 = Tournament(
        game_id=game2.game_id,
        orginizer_id=org.orginizer_id,
        tournament_name="Analytics Cup 2",
        start_date=datetime.now(timezone.utc) - timedelta(days=2),
        status=TournamentStatus.HAPPENING,
    )
    db.add_all([t1, t2])
    await db.flush()

    db.add_all(
        [
            Sponsor(
                tournament_id=t1.tournament_id,
                sponsor_name="Big Sponsor A",
                budget=Decimal("6000000.00"),
            ),
            Sponsor(
                tournament_id=t1.tournament_id,
                sponsor_name="Big Sponsor B",
                budget=Decimal("4000000.00"),
            ),
            Sponsor(
                tournament_id=t2.tournament_id,
                sponsor_name="Mid Sponsor",
                budget=Decimal("2000000.00"),
            ),
        ]
    )
    await db.flush()

    response = await client.get("/analytics/tournaments/financial")
    assert response.status_code == 200
    rows = response.json()

    assert len(rows) == 2

    r1, r2 = rows[0], rows[1]

    assert r1["game_id"] == game1.game_id
    assert r1["game_name"] == "Analytics Game Top"
    assert float(r1["total_sponsor_budget"]) == 10000000.00
    assert float(r1["avg_sponsorship_size"]) == 5000000.00
    assert r1["tournaments_count"] == 1
    assert r1["budget_rank"] == 1
    assert float(r1["market_share_percent"]) == 83.33

    assert r2["game_id"] == game2.game_id
    assert r2["game_name"] == "Analytics Game Second"
    assert float(r2["total_sponsor_budget"]) == 2000000.00
    assert float(r2["avg_sponsorship_size"]) == 2000000.00
    assert r2["budget_rank"] == 2
    assert float(r2["market_share_percent"]) == 16.67

    await db.rollback()



    
async def test_create_orginizer_and_tournament(client: AsyncClient, db: AsyncSession):
    data = {
        "orginizer_name": "Test New Orginizer",
        "game_id": 1,
        "tournament_name": "Test New Tournament",
        "start_date": "2026-12-20T12:00:00",
        "status": "planned",
        "prize": []
    }
    response = await client.post(
        "/tournaments/newAndOrginizer",
        json=data
    )
    assert response.status_code == 200
    assert response.json() == {"deleted_tournament_id": tid}

    check = (
        await db.execute(select(Tournament).where(Tournament.tournament_id == tid))
    ).scalar_one_or_none()
    assert check is None

    await db.execute(delete(Game).where(Game.game_id == game.game_id))
    await db.execute(delete(Orginizer).where(Orginizer.orginizer_id == org.orginizer_id))
    await db.execute(delete(ApiKey).where(ApiKey.api_key == api_key))
    await db.commit()


# ==========================================
# GET /tournaments/search
# ==========================================


async def test_search_tournaments_all(client: AsyncClient):
    response = await client.get("/tournaments/search")
    assert response.status_code == 200
    assert len(response.json()) >= 4


async def test_search_tournaments_filtered(client: AsyncClient):
    response = await client.get(
        "/tournaments/search",
        params={"q": "Katowice", "game_id": 1, "status": "done"},
    )
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["tournament_name"] == "IEM Katowice 2026"
    assert results[0]["orginizer_name"] == "ESL Gaming"


# ==========================================
# GET /analytics/tournaments/financial
# ==========================================


async def test_financial_analytics(client: AsyncClient):
    response = await client.get("/analytics/tournaments/financial")
    assert response.status_code == 200
    rows = response.json()

    # Знаходимо саме наші тестові ігри за game_id
    by_game_id = {row["game_id"]: row for row in rows}
    assert game1.game_id in by_game_id
    assert game2.game_id in by_game_id

    r1 = by_game_id[game1.game_id]
    r2 = by_game_id[game2.game_id]

    assert r1["game_name"] == "Analytics Game Top"
    assert float(r1["total_sponsor_budget"]) == 10000000.00
    assert float(r1["avg_sponsorship_size"]) == 5000000.00
    assert r1["tournaments_count"] == 1
    assert r1["budget_rank"] < r2["budget_rank"]

    assert r2["game_name"] == "Analytics Game Second"
    assert float(r2["total_sponsor_budget"]) == 2000000.00
    assert float(r2["avg_sponsorship_size"]) == 2000000.00
    assert "market_share_percent" in r1 and float(r1["market_share_percent"]) > 0

    await db.rollback()



    
async def test_create_orginizer_and_tournament(client: AsyncClient, db: AsyncSession):
    data = {
        "orginizer_name": "Test New Orginizer",
        "game_id": 1,
        "tournament_name": "Test New Tournament",
        "start_date": "2026-12-20T12:00:00",
        "status": "planned",
        "prize": []
    }
    response = await client.post(
        "/tournaments/newAndOrginizer",
        json=data
    )
    assert response.status_code == 200
    org_query = select(Orginizer).where(
        Orginizer.orginizer_name == "Test New Orginizer"
    )
    org_result = await db.execute(org_query)
    new_org = org_result.scalar_one_or_none()
    assert new_org is not None
    tour_query = select(Tournament).where(
        Tournament.tournament_name == "Test New Tournament"
    )
    tour_result = await db.execute(tour_query)
    new_tour = tour_result.scalar_one_or_none()
    assert new_tour is not None
    assert new_tour.orginizer_id == new_org.orginizer_id
    assert new_tour.game_id == 1
async def test_create_orginizer_and_tournament_invalid_game(client: AsyncClient, db: AsyncSession):
    data = {
        "orginizer_name": "Test Invalid Orginizer",
        "game_id": 999999,
        "tournament_name": "Test Invalid Tournament",
        "start_date": "2026-12-20T12:00:00",
        "status": "planned",
        "prize": []
    }
    response = await client.post(
        "/tournaments/newAndOrginizer",
        json=data
    )
    assert response.status_code == 409
    query = select(Orginizer).where(
        Orginizer.orginizer_name == "Test Invalid Orginizer"
    )
    result = await db.execute(query)
    assert result.scalar_one_or_none() is None