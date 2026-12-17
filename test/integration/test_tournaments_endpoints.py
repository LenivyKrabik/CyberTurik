from datetime import datetime, timedelta, timezone
from decimal import Decimal

from httpx import AsyncClient
from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from models.ApiKey import ApiKey
from models.Game import Game
from models.GameTeam import GameTeam
from models.Orginizer import Orginizer
from models.Sponsor import Sponsor
from models.Team import Team
from models.Tournament import Tournament, TournamentStatus
from models.TournamentParticipation import TournamentParticipation
from test.create_test_entries import (
    create_admin_api_key,
    create_regular_api_key,
    create_test_game,
    create_test_game_team,
    create_test_orginizer,
    create_test_team,
)

FAKE_API_KEY = "56e3eac6-38ca-6767-87b1-58c1b52d2f05"


# ==========================================
# POST /tournaments/
# ==========================================
async def test_create_tournament_success(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, "Tournament Game 1", "FPS")
    org = await create_test_orginizer(db, "Org 1")
    start_dt = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()
    payload = {
        "game_id": game.game_id,
        "orginizer_id": org.orginizer_id,
        "tournament_name": "Kyiv Major 2027",
        "start_date": start_dt,
        "prizes": [
            {"place": 1, "prize": "$50,000"},
            {"place": 2, "prize": "$20,000"},
        ],
        "sponsors": [{"sponsor_name": "HyperX", "budget": 70000.00}],
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": api_key}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["tournament_name"] == "Kyiv Major 2027"
    assert data["status"] == "planned"
    assert len(data["prizes"]) == 2
    assert len(data["sponsors"]) == 1

    # Очищення після успішного commit ендпоїнта
    await db.execute(
        delete(Tournament).where(Tournament.tournament_id == data["tournament_id"])
    )
    await db.execute(delete(Game).where(Game.game_id == game.game_id))
    await db.execute(delete(Orginizer).where(Orginizer.orginizer_id == org.orginizer_id))
    await db.execute(delete(ApiKey).where(ApiKey.api_key == api_key))
    await db.commit()


async def test_create_charity_tournament_without_prizes(
    client: AsyncClient, db: AsyncSession
):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, "Charity Game", "MOBA")
    org = await create_test_orginizer(db, "Charity Org")
    payload = {
        "game_id": game.game_id,
        "orginizer_id": org.orginizer_id,
        "tournament_name": "Charity Showmatch",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": api_key}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["prizes"] == []
    assert data["sponsors"] == []

    await db.execute(
        delete(Tournament).where(Tournament.tournament_id == data["tournament_id"])
    )
    await db.execute(delete(Game).where(Game.game_id == game.game_id))
    await db.execute(delete(Orginizer).where(Orginizer.orginizer_id == org.orginizer_id))
    await db.execute(delete(ApiKey).where(ApiKey.api_key == api_key))
    await db.commit()


async def test_create_tournament_no_api_key(client: AsyncClient):
    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "No Key Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
    }
    response = await client.post("/tournaments/", json=payload)
    assert response.status_code == 401


async def test_create_tournament_regular_api_key(client: AsyncClient, db: AsyncSession):
    regular_key = await create_regular_api_key(db)
    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Regular Key Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": regular_key}
    )
    assert response.status_code == 403
    await db.rollback()


async def test_create_tournament_fake_api_key(client: AsyncClient):
    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Fake Key Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": FAKE_API_KEY}
    )
    assert response.status_code == 403


async def test_create_tournament_invalid_api_key_format(client: AsyncClient):
    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Bad Key Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": "trust-me-bro"}
    )
    assert response.status_code == 422


async def test_create_tournament_past_date(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Past Cup",
        "start_date": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": api_key}
    )
    assert response.status_code == 400
    await db.rollback()


async def test_create_tournament_duplicate_prizes(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Duplicate Prizes Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
        "prizes": [
            {"place": 1, "prize": "$100"},
            {"place": 1, "prize": "$50"},
        ],
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": api_key}
    )
    assert response.status_code == 422
    await db.rollback()


async def test_create_tournament_invalid_fk_rollback(
    client: AsyncClient, db: AsyncSession
):
    api_key = await create_admin_api_key(db)
    before = (
        await db.execute(text("SELECT COUNT(*) FROM tournament"))
    ).scalar_one()
    payload = {
        "game_id": 999999,
        "orginizer_id": 1,
        "tournament_name": "Broken FK Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
        "prizes": [{"place": 1, "prize": "$1000"}],
    }
    response = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": api_key}
    )
    assert response.status_code == 400
    after = (
        await db.execute(text("SELECT COUNT(*) FROM tournament"))
    ).scalar_one()
    assert after == before
    await db.rollback()


# ==========================================
# PATCH /tournaments/{tournament_id}/start
# ==========================================
async def test_start_tournament_no_api_key(client: AsyncClient):
    response = await client.patch("/tournaments/3/start")
    assert response.status_code == 401


async def test_start_tournament_not_enough_teams(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    # Турнір 3 у mock_data має статус 'planned' і 0 учасників
    response = await client.patch(
        "/tournaments/3/start", headers={"x-api-key": api_key}
    )
    assert response.status_code == 400
    await db.rollback()


async def test_start_tournament_already_done_or_happening(
    client: AsyncClient, db: AsyncSession
):
    api_key = await create_admin_api_key(db)
    # Турнір 1 у mock_data має статус 'done'
    response = await client.patch(
        "/tournaments/1/start", headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    await db.rollback()


async def test_start_tournament_success(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, "Start Test Game", "FPS")
    org = await create_test_orginizer(db, "Start Org")
    t1 = await create_test_team(db, "Team Alpha", "Ukraine")
    t2 = await create_test_team(db, "Team Beta", "Sweden")
    gt1 = await create_test_game_team(db, t1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, t2.team_id, game.game_id)

    tournament = Tournament(
        game_id=game.game_id,
        orginizer_id=org.orginizer_id,
        tournament_name="Startable Cup",
        start_date=datetime.now(timezone.utc) + timedelta(days=2),
        status=TournamentStatus.PLANNED,
    )
    db.add(tournament)
    await db.flush()
    await db.refresh(tournament)

    db.add_all(
        [
            TournamentParticipation(
                tournament_id=tournament.tournament_id,
                game_team_id=gt1.game_team_id,
                place=1,
            ),
            TournamentParticipation(
                tournament_id=tournament.tournament_id,
                game_team_id=gt2.game_team_id,
                place=2,
            ),
        ]
    )
    await db.flush()

    response = await client.patch(
        f"/tournaments/{tournament.tournament_id}/start",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    assert response.json() == {
        "tournament_id": tournament.tournament_id,
        "status": "happening",
    }

    # Очищення
    await db.execute(
        delete(Tournament).where(Tournament.tournament_id == tournament.tournament_id)
    )
    await db.execute(
        delete(GameTeam).where(GameTeam.game_team_id.in_([gt1.game_team_id, gt2.game_team_id]))
    )
    await db.execute(delete(Team).where(Team.team_id.in_([t1.team_id, t2.team_id])))
    await db.execute(delete(Game).where(Game.game_id == game.game_id))
    await db.execute(delete(Orginizer).where(Orginizer.orginizer_id == org.orginizer_id))
    await db.execute(delete(ApiKey).where(ApiKey.api_key == api_key))
    await db.commit()


# ==========================================
# DELETE /tournaments/{tournament_id}
# ==========================================
async def test_delete_tournament_no_api_key(client: AsyncClient):
    response = await client.delete("/tournaments/4")
    assert response.status_code == 401


async def test_delete_tournament_not_cancelled(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    # Турнір 1 має статус 'done' -> 409
    response = await client.delete("/tournaments/1", headers={"x-api-key": api_key})
    assert response.status_code == 409
    await db.rollback()


async def test_delete_tournament_not_found(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.delete(
        "/tournaments/999999", headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    await db.rollback()


async def test_delete_tournament_success(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, "Delete Test Game", "RTS")
    org = await create_test_orginizer(db, "Delete Org")
    tournament = Tournament(
        game_id=game.game_id,
        orginizer_id=org.orginizer_id,
        tournament_name="Cancelled Cup To Delete",
        start_date=datetime.now(timezone.utc) + timedelta(days=5),
        status=TournamentStatus.CANCELLED,
    )
    db.add(tournament)
    await db.flush()
    await db.refresh(tournament)
    tid = tournament.tournament_id

    response = await client.delete(
        f"/tournaments/{tid}", headers={"x-api-key": api_key}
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