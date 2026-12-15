from datetime import datetime, timedelta, timezone
from httpx import AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from models.GameTeam import GameTeam
from models.Orginizer import Orginizer
from models.Tournament import Tournament, TournamentStatus
from models.TournamentParticipation import TournamentParticipation
from test.create_test_entries import (
    create_admin_api_key,
    create_regular_api_key,
    create_test_game,
    create_test_game_team,
    create_test_team,
)

FAKE_API_KEY = "56e3eac6-38ca-6767-87b1-58c1b52d2f05"


async def create_test_orginizer(db: AsyncSession, name: str = "Test Orginizer"):
    org = Orginizer(orginizer_name=name)
    db.add(org)
    await db.flush()
    await db.refresh(org)
    return org


# ==========================================
# POST /tournaments/
# ==========================================


async def test_create_tournament_success(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, "Tournament Game 1", "FPS")
    org = await create_test_orginizer(db, "Org 1")
    await db.commit()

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


async def test_create_charity_tournament_without_prizes(
    client: AsyncClient, db: AsyncSession
):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, "Charity Game", "MOBA")
    org = await create_test_orginizer(db, "Charity Org")
    await db.commit()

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


async def test_create_tournament_unauthorized(client: AsyncClient, db: AsyncSession):
    regular_key = await create_regular_api_key(db)
    await db.commit()

    payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Unauthorized Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
    }

    # Без ключа
    resp_no_key = await client.post("/tournaments/", json=payload)
    assert resp_no_key.status_code == 403

    # Звичайний ключ (не admin)
    resp_reg_key = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": regular_key}
    )
    assert resp_reg_key.status_code == 403

    # Неіснуючий UUID
    resp_fake_key = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": FAKE_API_KEY}
    )
    assert resp_fake_key.status_code == 403

    # Невалідний формат заголовка
    resp_bad_key = await client.post(
        "/tournaments/", json=payload, headers={"x-api-key": "trust-me-bro"}
    )
    assert resp_bad_key.status_code == 422


async def test_create_tournament_past_date_or_duplicate_prizes(
    client: AsyncClient, db: AsyncSession
):
    api_key = await create_admin_api_key(db)
    await db.commit()

    # Дата в минулому
    past_payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Past Cup",
        "start_date": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
    }
    resp_past = await client.post(
        "/tournaments/", json=past_payload, headers={"x-api-key": api_key}
    )
    assert resp_past.status_code == 400

    # Дублікат призових місць
    dup_prizes_payload = {
        "game_id": 1,
        "orginizer_id": 1,
        "tournament_name": "Duplicate Prizes Cup",
        "start_date": (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
        "prizes": [
            {"place": 1, "prize": "$100"},
            {"place": 1, "prize": "$50"},
        ],
    }
    resp_dup = await client.post(
        "/tournaments/", json=dup_prizes_payload, headers={"x-api-key": api_key}
    )
    assert resp_dup.status_code == 422


async def test_create_tournament_invalid_fk_rollback(
    client: AsyncClient, db: AsyncSession
):
    api_key = await create_admin_api_key(db)
    await db.commit()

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


# ==========================================
# PATCH /tournaments/{tournament_id}/start
# ==========================================


async def test_start_tournament_success_and_validations(
    client: AsyncClient, db: AsyncSession
):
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
    await db.commit()

    # Без API ключа -> 403
    resp_unauth = await client.patch(f"/tournaments/{tournament.tournament_id}/start")
    assert resp_unauth.status_code == 403

    # 0 команд -> 400
    resp_no_teams = await client.patch(
        f"/tournaments/{tournament.tournament_id}/start",
        headers={"x-api-key": api_key},
    )
    assert resp_no_teams.status_code == 400

    # Додаємо 2 команди-учасниці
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
    await db.commit()

    # Успішний старт -> 200
    resp_ok = await client.patch(
        f"/tournaments/{tournament.tournament_id}/start",
        headers={"x-api-key": api_key},
    )
    assert resp_ok.status_code == 200
    assert resp_ok.json() == {
        "tournament_id": tournament.tournament_id,
        "status": "happening",
    }

    # Повторний запуск уже активного турніру -> 409
    resp_again = await client.patch(
        f"/tournaments/{tournament.tournament_id}/start",
        headers={"x-api-key": api_key},
    )
    assert resp_again.status_code == 409


# ==========================================
# DELETE /tournaments/{tournament_id}
# ==========================================


async def test_delete_tournament_lifecycle(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    await db.commit()

    # Турнір 1 з mock_data має статус 'done' і завершені матчі -> 409
    resp_done = await client.delete(
        "/tournaments/1", headers={"x-api-key": api_key}
    )
    assert resp_done.status_code == 409

    # Неіснуючий турнір -> 404
    resp_404 = await client.delete(
        "/tournaments/999999", headers={"x-api-key": api_key}
    )
    assert resp_404.status_code == 404

    # Без ключа -> 403
    resp_403 = await client.delete("/tournaments/4")
    assert resp_403.status_code == 403

    # Турнір 4 з mock_data ('DreamHack Masters Stockholm') має статус 'cancelled' і 0 матчів -> 200
    resp_ok = await client.delete(
        "/tournaments/4", headers={"x-api-key": api_key}
    )
    assert resp_ok.status_code == 200
    assert resp_ok.json() == {"deleted_tournament_id": 4}

    check = (
        await db.execute(select(Tournament).where(Tournament.tournament_id == 4))
    ).scalar_one_or_none()
    assert check is None


# ==========================================
# GET /tournaments/search
# ==========================================


async def test_search_tournaments(client: AsyncClient):
    # Всі турніри з mock_data
    resp_all = await client.get("/tournaments/search")
    assert resp_all.status_code == 200
    assert len(resp_all.json()) >= 4

    # Пошук за назвою + статусом + game_id
    resp_filtered = await client.get(
        "/tournaments/search",
        params={"q": "Katowice", "game_id": 1, "status": "done"},
    )
    assert resp_filtered.status_code == 200
    results = resp_filtered.json()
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
    assert len(rows) >= 2

    # Перевіряємо структуру відповіді та сортування за рангом (у mock_data CS2 має 750k, Dota 2 має 295k)
    first = rows[0]
    assert first["game_name"] == "Counter-Strike 2"
    assert first["budget_rank"] == 1
    assert float(first["total_sponsor_budget"]) == 750000.00
    assert "market_share_percent" in first
    assert "avg_sponsorship_size" in first
