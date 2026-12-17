from datetime import datetime, timedelta, timezone
from models import *
from test.create_test_entries import *
from test.orm_obj_to_dict import *

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient

fake_api_key = "56e3eac6-38ca-6767-87b1-58c1b52d2f05"


# GET /matches/{match_id} - інформація про матч
async def test_get_match(db: AsyncSession, client: AsyncClient):
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(db, tournament.tournament_id)
    await create_test_match_participant(db, match.game_match_id, gt1.game_team_id)
    await create_test_match_participant(db, match.game_match_id, gt2.game_team_id)

    response = await client.get(f"/matches/{match.game_match_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["match_id"] == match.game_match_id
    assert data["tournament_id"] == tournament.tournament_id
    assert data["team1_id"] == team1.team_id
    assert data["team2_id"] == team2.team_id
    assert data["status"] == MatchStatus.PLANNED.value
    assert data["winner_id"] is None

    await db.rollback()


async def test_get_match_not_real_match(db: AsyncSession, client: AsyncClient):
    response = await client.get("/matches/69420")
    assert response.status_code == 404
    assert "матчу не існує" in response.json()["detail"].lower()


# POST /matches/new - новий матч (Вимагає прав адміна)
async def test_new_match(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match_date = datetime.now(timezone.utc) + timedelta(days=2)

    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": tournament.tournament_id,
            "team1_id": team1.team_id,
            "team2_id": team2.team_id,
            "match_date": match_date.isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["tournament_id"] == tournament.tournament_id
    assert data["team1_id"] == team1.team_id
    assert data["team2_id"] == team2.team_id
    assert datetime.fromisoformat(data["match_date"]) == match_date

    match_check = await db.execute(
        select(GameMatch).where(GameMatch.game_match_id == data["match_id"])
    )
    match_obj = match_check.scalar_one()
    assert match_obj.tournament_id == tournament.tournament_id
    assert match_obj.status == MatchStatus.PLANNED

    participants_check = await db.execute(
        select(MatchParticipant).where(
            MatchParticipant.game_match_id == data["match_id"]
        )
    )
    participants = participants_check.scalars().all()
    assert {p.game_team_id for p in participants} == {gt1.game_team_id, gt2.game_team_id}
    assert all(p.is_winner is None for p in participants)

    await db.rollback()


async def test_new_match_no_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": 1,
            "team1_id": 1,
            "team2_id": 2,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
    )
    assert response.status_code == 401


async def test_new_match_fake_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": 1,
            "team1_id": 1,
            "team2_id": 2,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
        headers={"x-api-key": fake_api_key},
    )
    assert response.status_code == 403


async def test_new_match_no_rights(db: AsyncSession, client: AsyncClient):
    api_key = await create_regular_api_key(db)
    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": 1,
            "team1_id": 1,
            "team2_id": 2,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 403

    await db.rollback()


async def test_new_match_team1_not_exist(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team2 = await create_test_team(db, team_name="Test team 2")
    await create_test_game_team(db, team2.team_id, game.game_id)

    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": tournament.tournament_id,
            "team1_id": 69420,
            "team2_id": team2.team_id,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()


async def test_new_match_team2_not_exist(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    await create_test_game_team(db, team1.team_id, game.game_id)

    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": tournament.tournament_id,
            "team1_id": team1.team_id,
            "team2_id": 69420,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()


async def test_new_match_tournament_not_exist(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")

    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": 69420,
            "team1_id": team1.team_id,
            "team2_id": team2.team_id,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "турніру не існує" in response.json()["detail"].lower()
    await db.rollback()


async def test_new_match_date_not_in_future(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    await create_test_game_team(db, team1.team_id, game.game_id)
    await create_test_game_team(db, team2.team_id, game.game_id)

    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": tournament.tournament_id,
            "team1_id": team1.team_id,
            "team2_id": team2.team_id,
            "match_date": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 422
    assert "дата проведення в минулому" in response.json()["detail"].lower()
    await db.rollback()


async def test_new_match_team_not_in_game(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    await create_test_game_team(db, team1.team_id, game.game_id)

    response = await client.post(
        "/matches/new",
        json={
            "tournament_id": tournament.tournament_id,
            "team1_id": team1.team_id,
            "team2_id": team2.team_id,
            "match_date": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 409
    assert "команда не приймає участь в грі" in response.json()["detail"].lower()
    await db.rollback()


# PATCH /matches/{match_id}/start - почати матч (Вимагає прав адміна)
async def test_start_match(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.PLANNED,
        match_date=datetime.now(timezone.utc) + timedelta(days=2),
    )
    await create_test_match_participant(db, match.game_match_id, gt1.game_team_id)
    await create_test_match_participant(db, match.game_match_id, gt2.game_team_id)

    before_start = datetime.now(timezone.utc)
    response = await client.patch(
        f"/matches/{match.game_match_id}/start",
        headers={"x-api-key": api_key},
    )
    after_start = datetime.now(timezone.utc)

    assert response.status_code == 200
    data = response.json()
    assert data["match_id"] == match.game_match_id
    assert data["tournament_id"] == tournament.tournament_id
    assert data["team1_id"] == team1.team_id
    assert data["team2_id"] == team2.team_id
    started_at = datetime.fromisoformat(data["match_date"])
    assert before_start <= started_at <= after_start

    await db.refresh(match)
    assert match.status == MatchStatus.IN_PROGRESS
    assert before_start <= match.match_date <= after_start

    await db.rollback()


async def test_start_match_no_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.patch("/matches/1/start")
    assert response.status_code == 401


async def test_start_match_fake_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.patch(
        "/matches/1/start",
        headers={"x-api-key": fake_api_key},
    )
    assert response.status_code == 403


async def test_start_match_no_rights(db: AsyncSession, client: AsyncClient):
    api_key = await create_regular_api_key(db)
    response = await client.patch(
        "/matches/1/start",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 403

    await db.rollback()


async def test_start_match_not_real_match(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    response = await client.patch(
        "/matches/69420/start",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "матчу не існує" in response.json()["detail"].lower()
    await db.rollback()


async def test_start_match_already_started(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.IN_PROGRESS,
    )
    await create_test_match_participant(db, match.game_match_id, gt1.game_team_id)
    await create_test_match_participant(db, match.game_match_id, gt2.game_team_id)

    response = await client.patch(
        f"/matches/{match.game_match_id}/start",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 409
    assert "матч вже почався" in response.json()["detail"].lower()
    await db.rollback()


# POST /matches/{match_id}/winner - визначити переможця матчу (Вимагає прав адміна)
async def test_set_match_winner(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.IN_PROGRESS,
    )
    p1 = await create_test_match_participant(db, match.game_match_id, gt1.game_team_id)
    p2 = await create_test_match_participant(db, match.game_match_id, gt2.game_team_id)

    response = await client.post(
        f"/matches/{match.game_match_id}/winner",
        json={"team_id": team1.team_id},
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["match_id"] == match.game_match_id
    assert data["tournament_id"] == tournament.tournament_id
    assert data["team1_id"] == team1.team_id
    assert data["team2_id"] == team2.team_id
    assert data["status"] == MatchStatus.FINISHED.value
    assert data["winner_id"] == team1.team_id

    await db.refresh(match)
    await db.refresh(p1)
    await db.refresh(p2)
    assert match.status == MatchStatus.FINISHED
    assert p1.is_winner is True
    assert p2.is_winner is False

    await db.rollback()


async def test_set_match_winner_no_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.post(
        "/matches/1/winner",
        json={"team_id": 1},
    )
    assert response.status_code == 401


async def test_set_match_winner_fake_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.post(
        "/matches/1/winner",
        json={"team_id": 1},
        headers={"x-api-key": fake_api_key},
    )
    assert response.status_code == 403


async def test_set_match_winner_no_rights(db: AsyncSession, client: AsyncClient):
    api_key = await create_regular_api_key(db)
    response = await client.post(
        "/matches/1/winner",
        json={"team_id": 1},
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 403

    await db.rollback()


async def test_set_match_winner_not_real_match(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/matches/69420/winner",
        json={"team_id": 1},
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "матчу не існує" in response.json()["detail"].lower()
    await db.rollback()


async def test_set_match_winner_match_has_winner(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.FINISHED,
    )
    p1 = await create_test_match_participant(
        db, match.game_match_id, gt1.game_team_id, is_winner=True
    )
    p2 = await create_test_match_participant(
        db, match.game_match_id, gt2.game_team_id, is_winner=False
    )

    response = await client.post(
        f"/matches/{match.game_match_id}/winner",
        json={"team_id": team2.team_id},
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["match_id"] == match.game_match_id
    assert data["status"] == MatchStatus.FINISHED.value
    assert data["winner_id"] == team2.team_id

    await db.refresh(p1)
    await db.refresh(p2)
    assert p1.is_winner is False
    assert p2.is_winner is True

    await db.rollback()

# PATCH /matches/{match_id}/cancel - відмінити матч (Вимагає прав адміна)
async def test_cancel_match(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.PLANNED,
    )
    await create_test_match_participant(db, match.game_match_id, gt1.game_team_id)
    await create_test_match_participant(db, match.game_match_id, gt2.game_team_id)

    response = await client.patch(
        f"/matches/{match.game_match_id}/cancel",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["match_id"] == match.game_match_id
    assert data["tournament_id"] == tournament.tournament_id
    assert data["team1_id"] == team1.team_id
    assert data["team2_id"] == team2.team_id
    assert data["status"] == MatchStatus.CANCELLED.value
    assert data["winner_id"] is None

    await db.refresh(match)
    assert match.status == MatchStatus.CANCELLED

    await db.rollback()


async def test_cancel_match_fake_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.patch(
        "/matches/1/cancel",
        headers={"x-api-key": fake_api_key},
    )
    assert response.status_code == 403


async def test_cancel_match_no_api_key(db: AsyncSession, client: AsyncClient):
    response = await client.patch("/matches/1/cancel")
    assert response.status_code == 401


async def test_cancel_match_no_rights(db: AsyncSession, client: AsyncClient):
    api_key = await create_regular_api_key(db)
    response = await client.patch(
        "/matches/1/cancel",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 403

    await db.rollback()


async def test_cancel_match_match_already_canceled(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.CANCELLED,
    )
    await create_test_match_participant(db, match.game_match_id, gt1.game_team_id)
    await create_test_match_participant(db, match.game_match_id, gt2.game_team_id)

    response = await client.patch(
        f"/matches/{match.game_match_id}/cancel",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 409
    assert "матч вже відмінено" in response.json()["detail"].lower()
    await db.rollback()


async def test_cancel_match_match_finished(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db)
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(db, game.game_id, org.orginizer_id)
    team1 = await create_test_team(db, team_name="Test team 1")
    team2 = await create_test_team(db, team_name="Test team 2")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    match = await create_test_game_match(
        db,
        tournament.tournament_id,
        status=MatchStatus.FINISHED,
    )
    await create_test_match_participant(db, match.game_match_id, gt1.game_team_id, is_winner=True)
    await create_test_match_participant(db, match.game_match_id, gt2.game_team_id, is_winner=False)

    response = await client.patch(
        f"/matches/{match.game_match_id}/cancel",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 409
    assert "матч вже завершено" in response.json()["detail"].lower()
    await db.rollback()

async def test_cancel_match_fake_match(db: AsyncSession, client: AsyncClient):
    api_key = await create_admin_api_key(db)
    response = await client.patch(
        f"/matches/69420/cancel",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "матчу не існує" in response.json()["detail"].lower()
    await db.rollback()