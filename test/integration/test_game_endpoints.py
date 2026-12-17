from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient
from models.Game import Game
from models.GameMatch import MatchStatus
from models.Tournament import Tournament, TournamentStatus
from sqlalchemy import delete, select, func

from test.create_test_entries import *
from test.orm_obj_to_dict import *

fake_api_key = "56e3eac6-38ca-6767-87b1-58c1b52d2f05"

async def test_new_game_authorized(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/games/new",
                json={
                    "game_name":"Test Game",
                    "game_genre": "other"
                    },
                headers={"x-api-key":api_key}
                )
    assert response.status_code == 200
    game = response.json()
    assert game["game_name"] == "Test Game"
    assert game["game_genre"] == "other"

    request = select(Game).where(Game.game_name == "Test Game")
    check = await db.execute(request)
    assert game == game_obj_to_dict(check.scalar_one())

    await db.rollback()

async def test_new_game_no_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post("/games/new",
                    json={
                        "game_name":"Test Game",
                        "game_genre": "other"
                        }
                    )
    assert response.status_code == 401

async def test_new_game_not_real_api_key(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.post("/games/new",
                    json={
                        "game_name":"Test Game",
                        "game_genre": "other"
                        },
                    headers={"x-api-key":fake_api_key}
                    )
    assert response.status_code == 403
    
async def test_new_game_not_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post("/games/new",
                    json={
                        "game_name":"Test Game",
                        "game_genre": "other"
                        },
                    headers={'x-api-key': "trust-me-bro"}
                    )
    assert response.status_code == 422

    await db.rollback()

async def test_new_game_repeating(client: AsyncClient, db:AsyncSession):
    test_game = await create_test_game(db, "Test Game", "other")
    api_key = await create_admin_api_key(db)
    response = await client.post("/games/new",
                json={
                    "game_name":"Test Game",
                    "game_genre": "other"
                    },
                headers={"x-api-key":api_key}
                )
    assert response.status_code == 409
    assert "гра вже існує" in response.json()["detail"].lower()
    await db.rollback()
    

async def test_new_game_not_real_genre(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/games/new",
                json={
                    "game_name":"Test Game",
                    "game_genre": "trust-me-bro"
                    },
                headers={'x-api-key': api_key}
                )
    assert response.status_code == 422

async def test_new_game_empty_name(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/games/new",
                json={
                    "game_name":"Test Game",
                    "game_genre": "trust-me-bro"
                    },
                headers={'x-api-key': api_key}
                )
    assert response.status_code == 422

async def test_search_games_basic(client: AsyncClient, db:AsyncSession):
    test_game = await create_test_game(db)
    expected_dict = game_obj_to_dict(test_game)

    response = await client.get("/games/")
    assert response.status_code == 200
    games = response.json()
    assert len(games["games"]) != 0
    assert expected_dict in games["games"]
    await db.rollback()

async def test_search_games_offset_bigger_than_int_64(client: AsyncClient):
    response = await client.get("/games/?offset=999999999999999999999999999999")

    assert response.status_code == 422

async def test_search_games_offset_too_big(client: AsyncClient, db:AsyncSession):
    request = select(func.count(Game.game_name))
    games_count = await db.execute(request)
    response = await client.get(f"/games/?offset={games_count.scalar_one()+1}")

    assert response.status_code == 406

async def test_game_teams(client: AsyncClient, db:AsyncSession):
    game = await create_test_game(db)
    team = await create_test_team(db)
    game_team = await create_test_game_team(db, team.team_id, game.game_id)

    response = await client.get(f"/games/teams/{game.game_id}")

    assert response.status_code == 200
    obj = {
        "team_id" : team.team_id,
        "team_name" : team.team_name,
        "country" : team.country
    }
    assert obj in response.json()["teams"]

    await db.rollback()

async def test_game_teams_offset_too_big(client: AsyncClient, db:AsyncSession):
    game = await create_test_game(db)
    team = await create_test_team(db)
    game_team = await create_test_game_team(db, team.team_id, game.game_id)

    response = await client.get(f"/games/teams/{game.game_id}?offset=10")

    assert response.status_code == 406


# GET /analitics/games/activity
async def test_games_activity(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, game_name="Test Game")
    org = await create_test_orginizer(db)
    tournament = await create_test_tournament(
        db,
        game.game_id,
        org.orginizer_id,
        start_date=datetime.now(timezone.utc) - timedelta(days=10),
        status=TournamentStatus.HAPPENING,
    )
    await create_test_game_match(db, tournament.tournament_id, status=MatchStatus.FINISHED)

    response = await client.get(
        "/analitics/games/activity",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    rankings = response.json()["rankings"]
    assert rankings == [
        {"rank": 1, "game_name": "Counter-Strike 2", "match_count": 3},
        {"rank": 1, "game_name": "Dota 2", "match_count": 3},
        {"rank": 2, "game_name": "Test Game", "match_count": 1},
    ]

    await db.rollback()


async def test_games_activity_excludes_cancelled_and_old(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    game = await create_test_game(db, game_name="Test Game")
    org = await create_test_orginizer(db)

    cancelled_tournament = await create_test_tournament(
        db,
        game.game_id,
        org.orginizer_id,
        tournament_name="Test Tournament 1",
        start_date=datetime.now(timezone.utc) - timedelta(days=5),
        status=TournamentStatus.CANCELLED,
    )
    await create_test_game_match(
        db, cancelled_tournament.tournament_id, status=MatchStatus.FINISHED
    )

    active_tournament = await create_test_tournament(
        db,
        game.game_id,
        org.orginizer_id,
        tournament_name="Test Tournament 2",
        start_date=datetime.now(timezone.utc) - timedelta(days=5),
        status=TournamentStatus.HAPPENING,
    )
    await create_test_game_match(
        db, active_tournament.tournament_id, status=MatchStatus.CANCELLED
    )

    old_tournament = await create_test_tournament(
        db,
        game.game_id,
        org.orginizer_id,
        tournament_name="Test Tournament 3",
        start_date=datetime.now(timezone.utc) - timedelta(days=400),
        status=TournamentStatus.DONE,
    )
    await create_test_game_match(
        db, old_tournament.tournament_id, status=MatchStatus.FINISHED
    )

    response = await client.get(
        "/analitics/games/activity",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 200
    game_names = [row["game_name"] for row in response.json()["rankings"]]
    assert "Test Game" not in game_names

    await db.rollback()


async def test_games_activity_no_api_key(client: AsyncClient, db: AsyncSession):
    response = await client.get("/analitics/games/activity")
    assert response.status_code == 401


async def test_games_activity_fake_api_key(client: AsyncClient, db: AsyncSession):
    response = await client.get(
        "/analitics/games/activity",
        headers={"x-api-key": fake_api_key},
    )
    assert response.status_code == 403


async def test_games_activity_no_rights(client: AsyncClient, db: AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.get(
        "/analitics/games/activity",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 403

    await db.rollback()


async def test_games_activity_no_tournaments(client: AsyncClient, db: AsyncSession):
    api_key = await create_admin_api_key(db)
    await db.execute(delete(Tournament))
    await db.flush()

    response = await client.get(
        "/analitics/games/activity",
        headers={"x-api-key": api_key},
    )
    assert response.status_code == 404
    assert "за останній рік не було турнірів" in response.json()["detail"].lower()

    await db.rollback()