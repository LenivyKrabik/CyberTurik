from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient
from models.Game import Game
from sqlalchemy import select, func

from test.create_test_entries import *

def game_obj_to_dict(obj:Game):
    return{
        "game_id":obj.game_id,
        "game_name":obj.game_name,
        "game_genre":obj.game_genre
    }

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
    assert response.status_code == 403

async def test_new_game_not_real_api_key(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.post("/games/new",
                    json={
                        "game_name":"Test Game",
                        "game_genre": "other"
                        },
                    headers={"x-api_key":"56e3eac6-38ca-4b4c-87b1-58c1b52d2f05"}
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
    assert response.json()["detail"] == "Гра вже існує"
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
        "game_team_id" : game_team.game_team_id,
        "game_id" : game_team.game_id,
        "team_id" : game_team.team_id
    }
    assert obj in response.json()["teams"]

    await db.rollback()

async def test_game_teams_nogame(client: AsyncClient):
    response = await client.get(f"/games/teams/")

    assert response.status_code == 404

async def test_game_teams_offset_too_big(client: AsyncClient, db:AsyncSession):
    game = await create_test_game(db)
    team = await create_test_team(db)
    game_team = await create_test_game_team(db, team.team_id, game.game_id)

    response = await client.get(f"/games/teams/{game.game_id}?offset=10")

    assert response.status_code == 406