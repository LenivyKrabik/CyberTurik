from datetime import date
from models import *
from test.create_test_entries import *
from test.orm_obj_to_dict import *

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient

fake_api_key = "56e3eac6-38ca-6767-87b1-58c1b52d2f05"

# GET /players - всі гравці
async def test_players_search(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, nickname="AlphaOne")
    await create_test_player(db, nickname="BetaTwo")
    response = await client.get("/players/", params={"nickname": "Alpha", "limit": 10, "offset": 0})
    assert response.status_code == 200
    data = response.json()
    assert "players" in data
    assert len(data["players"]) == 1
    assert data["players"][0]["player_id"] == p1.player_id
    assert data["players"][0]["nickname"] == "AlphaOne"
    await db.rollback()

async def test_players_search_no_queries(client: AsyncClient, db:AsyncSession):
    await create_test_player(db, nickname="PlayerOne")
    await create_test_player(db, nickname="PlayerTwo")
    response = await client.get("/players/")
    assert response.status_code == 200
    data = response.json()
    assert "players" in data
    assert len(data["players"]) >= 2
    await db.rollback()

async def test_players_search_not_real_country(client: AsyncClient, db:AsyncSession):
    response = await client.get("/players/", params={"country": "Arstotzka"})
    assert response.status_code == 422

async def test_players_search_offset_too_big(client: AsyncClient, db:AsyncSession):
    await create_test_player(db, nickname="OnlyPlayer")
    response = await client.get("/players/", params={"offset": 10000})
    assert response.status_code == 406
    await db.rollback()

async def test_players_search_no_results(client: AsyncClient, db:AsyncSession):
    response = await client.get("/players/", params={"nickname": "SexInstructor3000"})
    assert response.status_code == 406

# GET /players/{player_id} - дані про конкретного гравця
async def test_player_info(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, "InfoGuy", "Ben", "Dover", "USA", date(2000, 1, 15))
    response = await client.get(f"/players/{player.player_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["nickname"] == "InfoGuy"
    assert data["first_name"] == "Ben"
    assert data["last_name"] == "Dover"
    assert data["country"] == "USA"
    assert data["date_of_birth"] == "2000-01-15"
    await db.rollback()

async def test_player_info_fake_player(client: AsyncClient, db:AsyncSession):
    response = await client.get("/players/999999")
    assert response.status_code == 404
    assert "гравця не існує" in response.json()["detail"].lower()

async def test_player_info_not_id(client: AsyncClient, db:AsyncSession):
    response = await client.get("/players/not_an_id")
    assert response.status_code == 422

# POST /players/new - додати нового гравця (Вимагає прав адміна)
async def test_new_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/players/new",
        json={
            "nickname": "NewPlayer1",
            "first_name": "Mike",
            "last_name": "Oochie",
            "date_of_birth": "2002-05-20",
            "country": "Ukraine"
        },
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nickname"] == "NewPlayer1"
    assert data["first_name"] == "Mike"
    assert data["last_name"] == "Oochie"
    assert data["date_of_birth"] == "2002-05-20"
    assert data["country"] == "Ukraine"
    res = await db.execute(select(Player).where(Player.nickname == "NewPlayer1"))
    assert res.scalar_one_or_none() is not None
    await db.rollback()

async def test_new_player_fake_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post(
        "/players/new",
        json={"nickname": "P1", "first_name": "Gabe", "last_name": "Itch", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": fake_api_key}
    )
    assert response.status_code == 403

async def test_new_player_giberish_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post(
        "/players/new",
        json={"nickname": "P1", "first_name": "Gabe", "last_name": "Itch", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": "trust-me-bro"}
    )
    assert response.status_code == 422

async def test_new_player_no_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post(
        "/players/new",
        json={"nickname": "P1", "first_name": "Gabe", "last_name": "Itch", "date_of_birth": "2000-01-01", "country": "USA"}
    )
    assert response.status_code == 401

async def test_new_player_not_admin(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.post(
        "/players/new",
        json={"nickname": "P1", "first_name": "Gabe", "last_name": "Itch", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 403
    await db.rollback()

async def test_new_player_nickname_taken(client: AsyncClient, db:AsyncSession):
    await create_test_player(db, nickname="TakenNick")
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/players/new",
        json={"nickname": "TakenNick", "first_name": "Ben", "last_name": "Dover", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    assert "нік вже зайнятий" in response.json()["detail"].lower()
    await db.rollback()

async def test_new_player_not_real_country(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/players/new",
        json={"nickname": "P2", "first_name": "Ben", "last_name": "Dover", "date_of_birth": "2000-01-01", "country": "Arstozka"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 422
    await db.rollback()

async def test_new_player_empty_first_name(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/players/new",
        json={"nickname": "P3", "first_name": "", "last_name": "B", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 422
    await db.rollback()

async def test_new_player_empty_last_name(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/players/new",
        json={"nickname": "P4", "first_name": "A", "last_name": "", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 422
    await db.rollback()

async def test_new_player_empty_nickname(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post(
        "/players/new",
        json={"nickname": "", "first_name": "A", "last_name": "B", "date_of_birth": "2000-01-01", "country": "USA"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 422
    await db.rollback()

# POST /players/{player_id}/retire - закінчити кар'єру гравця (Вимагає прав адміна)
async def test_retire_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="RetireGuy")
    team = await create_test_team(db, team_name="RetireTeam")
    game = await create_test_game(db, game_name="RetireGame")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id, date(2024, 1, 1), None, "Player")

    response = await client.post(f"/players/{player.player_id}/retire",
                                headers={"x-api-key": api_key})
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["nickname"] == "RetireGuy"
    assert tp.leave_date is not None
    await db.rollback()

async def test_retire_player_fake_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db)
    response = await client.post(f"/players/{player.player_id}/retire", headers={"x-api-key": fake_api_key})
    assert response.status_code == 403

async def test_retire_player_giberish_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db)
    response = await client.post(f"/players/{player.player_id}/retire", headers={"x-api-key": "trust-me-bro"})
    assert response.status_code == 422

async def test_retire_player_no_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db)
    response = await client.post(f"/players/{player.player_id}/retire")
    assert response.status_code == 401

async def test_retire_player_not_admin(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    player = await create_test_player(db)
    response = await client.post(f"/players/{player.player_id}/retire", headers={"x-api-key": api_key})
    assert response.status_code == 403
    await db.rollback()

async def test_retire_player_not_real_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/players/999999/retire", headers={"x-api-key": api_key})
    assert response.status_code == 404
    await db.rollback()

async def test_retire_player_player_not_in_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="FreeBirdYeah")
    response = await client.post(f"/players/{player.player_id}/retire", headers={"x-api-key": api_key})
    assert response.status_code == 409
    await db.rollback()

# POST /players/{player_id}/joinTeam - додати до команди (Вимагає прав адміна)
async def test_player_join_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="JoinGuy")
    team = await create_test_team(db, team_name="JoinTeam")
    game = await create_test_game(db, game_name="JoinGame")
    await create_test_game_team(db, team.team_id, game.game_id)

    response = await client.post(
        f"/players/{player.player_id}/joinTeam",
        json={"team_id": team.team_id, "game_id": game.game_id, "role": "Player", "join_date": "2025-01-10"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["nickname"] == "JoinGuy"
    assert data["team_id"] == team.team_id
    assert data["team_name"] == "JoinTeam"
    assert data["game_id"] == game.game_id
    assert data["game_name"] == "JoinGame"
    await db.rollback()

async def test_player_join_team_fake_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, nickname="JoinGuy")
    team = await create_test_team(db, team_name="JoinTeam")
    game = await create_test_game(db, game_name="JoinGame")
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(f"/players/{player.player_id}/joinTeam",
                                json={
                                    "team_id": team.team_id,
                                    "game_id": game.game_id
                                },
                                headers={"x-api-key": fake_api_key})
    assert response.status_code == 403
    await db.rollback()

async def test_player_join_team_no_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, nickname="JoinGuy")
    team = await create_test_team(db, team_name="JoinTeam")
    game = await create_test_game(db, game_name="JoinGame")
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(f"/players/{player.player_id}/joinTeam",
                                json={
                                    "team_id": team.team_id,
                                    "game_id": game.game_id
                                })
    assert response.status_code == 401
    await db.rollback()

async def test_player_join_team_not_admin(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    player = await create_test_player(db, nickname="JoinGuy")
    team = await create_test_team(db, team_name="JoinTeam")
    game = await create_test_game(db, game_name="JoinGame")
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(f"/players/{player.player_id}/joinTeam",
                                json={
                                    "team_id": team.team_id,
                                    "game_id": game.game_id
                                },
                                headers={"x-api-key": api_key})
    assert response.status_code == 403
    await db.rollback()

async def test_player_join_team_not_real_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    team = await create_test_team(db, team_name="JT1")
    game = await create_test_game(db, game_name="JG1")
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(
        "/players/999999/joinTeam",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гравця не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_join_team_not_real_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="JP2")
    game = await create_test_game(db, game_name="JG2")
    response = await client.post(
        f"/players/{player.player_id}/joinTeam",
        json={"team_id": 999999, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_join_team_not_real_game(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="Tachyon")
    team = await create_test_team(db, team_name="Agnes")
    response = await client.post(
        f"/players/{player.player_id}/joinTeam",
        json={"team_id": team.team_id, "game_id": 999999},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гри не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_join_team_not_real_team_role(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db)
    team = await create_test_team(db)
    game = await create_test_game(db)
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(
        "/players/1/joinTeam",
        json={"team_id": team.team_id, "game_id": game.game_id, "team_role": "AbuseGoblin"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 422
    await db.rollback()

async def test_player_join_team_no_team_role(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="TestPlayer")
    team = await create_test_team(db, team_name="Test Team")
    game = await create_test_game(db, game_name="Test Game")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(
        f"/players/{player.player_id}/joinTeam",
        json={"team_id": team.team_id, "game_id": game.game_id, "join_date": "2025-01-10"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["nickname"] == "TestPlayer"
    assert data["team_id"] == team.team_id
    assert data["team_name"] == "Test Team"
    assert data["game_id"] == game.game_id
    assert data["game_name"] == "Test Game"
    db_tp = (await db.execute(select(TeamPlayer)
                            .where(TeamPlayer.game_team_id == gt.game_team_id,
                                    TeamPlayer.player_id == player.player_id))).scalar_one_or_none()
    assert db_tp is not None
    assert db_tp.team_role == "Player"
    await db.rollback()

async def test_player_join_team_no_join_date(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="TestPlayer")
    team = await create_test_team(db, team_name="Test Team")
    game = await create_test_game(db, game_name="Test Game")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(
        f"/players/{player.player_id}/joinTeam",
        json={"team_id": team.team_id, "game_id": game.game_id, "team_role": "Player"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["nickname"] == "TestPlayer"
    assert data["team_id"] == team.team_id
    assert data["team_name"] == "Test Team"
    assert data["game_id"] == game.game_id
    assert data["game_name"] == "Test Game"
    db_tp = (await db.execute(select(TeamPlayer)
                            .where(TeamPlayer.game_team_id == gt.game_team_id,
                                    TeamPlayer.player_id == player.player_id))).scalar_one_or_none()
    assert db_tp is not None
    assert db_tp.join_date == date.today()
    await db.rollback()

# POST /players/{player_id}/leaveTeam - прибрати з команди (Вимагає прав адміна).
async def test_player_leave_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="LeaveGuy")
    team = await create_test_team(db, team_name="LeaveTeam")
    game = await create_test_game(db, game_name="LeaveGame")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id)

    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["team_id"] == team.team_id
    assert data["game_id"] == game.game_id
    assert tp.leave_date is not None
    await db.rollback()

async def test_player_leave_team_fake_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, nickname="LeaveGuy")
    team = await create_test_team(db, team_name="LeaveTeam")
    game = await create_test_game(db, game_name="LeaveGame")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id)
    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": fake_api_key}
    )
    assert response.status_code == 403
    await db.rollback()

async def test_player_leave_team_no_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, nickname="LeaveGuy")
    team = await create_test_team(db, team_name="LeaveTeam")
    game = await create_test_game(db, game_name="LeaveGame")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id)
    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": team.team_id, "game_id": game.game_id}
        )
    assert response.status_code == 401
    await db.rollback()

async def test_player_leave_team_no_rights(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    player = await create_test_player(db, nickname="LeaveGuy")
    team = await create_test_team(db, team_name="LeaveTeam")
    game = await create_test_game(db, game_name="LeaveGame")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id)
    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
        )
    assert response.status_code == 403
    await db.rollback()

async def test_player_leave_team_not_real_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="LeaveGuy")
    team = await create_test_team(db, team_name="LeaveTeam")
    game = await create_test_game(db, game_name="LeaveGame")
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id)
    response = await client.post(
        f"/players/99999/leaveTeam",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
        )
    assert response.status_code == 404
    await db.rollback()

async def test_player_leave_team_player_not_in_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="NotInTeamGuy")
    team = await create_test_team(db, team_name="NITTeam")
    game = await create_test_game(db, game_name="NITGame")
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    assert "гравець не в команді" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_leave_team_not_real_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="LNRTeam")
    game = await create_test_game(db, game_name="LNRGame")
    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": 999999, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_leave_team_not_real_game(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="LNRGPlayer")
    team = await create_test_team(db, team_name="LNRGTeam")
    response = await client.post(
        f"/players/{player.player_id}/leaveTeam",
        json={"team_id": team.team_id, "game_id": 999999},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гри не існує" in response.json()["detail"].lower()
    await db.rollback()

# PATCH /players/{player_id}/changeTeam - змінити команду гравця (Вимагає прав адміна)
async def test_player_change_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="ChangeGuy")
    team1 = await create_test_team(db, team_name="OldTeam")
    team2 = await create_test_team(db, team_name="NewTeam")
    game = await create_test_game(db, game_name="ChangeGame")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt1.game_team_id)

    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": team2.team_id, "role": "Player"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["team_id"] == team2.team_id
    assert data["team_name"] == "NewTeam"
    assert data["game_id"] == game.game_id
    assert data["role"] == "Player"
    await db.rollback()

async def test_player_change_team_fake_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, nickname="ChangeGuy")
    team1 = await create_test_team(db, team_name="OldTeam")
    team2 = await create_test_team(db, team_name="NewTeam")
    game = await create_test_game(db, game_name="ChangeGame")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt1.game_team_id)
    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": team2.team_id, "role": "Player"},
        headers={"x-api-key": fake_api_key}
    )
    assert response.status_code == 403
    await db.rollback()

async def test_player_change_team_no_api_key(client: AsyncClient, db:AsyncSession):
    player = await create_test_player(db, nickname="ChangeGuy")
    team1 = await create_test_team(db, team_name="OldTeam")
    team2 = await create_test_team(db, team_name="NewTeam")
    game = await create_test_game(db, game_name="ChangeGame")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt1.game_team_id)
    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": team2.team_id, "role": "Player"}
    )
    assert response.status_code == 401
    await db.rollback()

async def test_player_change_team_no_rights(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    player = await create_test_player(db, nickname="ChangeGuy")
    team1 = await create_test_team(db, team_name="OldTeam")
    team2 = await create_test_team(db, team_name="NewTeam")
    game = await create_test_game(db, game_name="ChangeGame")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt1.game_team_id)
    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": team2.team_id, "role": "Player"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 403
    await db.rollback()

async def test_player_change_team_not_real_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="ChangeGuy")
    team1 = await create_test_team(db, team_name="OldTeam")
    team2 = await create_test_team(db, team_name="NewTeam")
    game = await create_test_game(db, game_name="ChangeGame")
    gt1 = await create_test_game_team(db, team1.team_id, game.game_id)
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt1.game_team_id)
    response = await client.patch(
        f"/players/{player.player_id+1}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": team2.team_id, "role": "Player"},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гравця не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_change_team_player_not_in_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="ChangeGuy")
    team2 = await create_test_team(db, team_name="NewTeam")
    game = await create_test_game(db, game_name="ChangeGame")
    gt2 = await create_test_game_team(db, team2.team_id, game.game_id)
    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": team2.team_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["team_id"] == team2.team_id
    assert data["team_name"] == "NewTeam"
    assert data["game_id"] == game.game_id
    assert data["role"] == "Player"
    await db.rollback()

async def test_player_change_team_not_real_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="CTFakeTeam")
    game = await create_test_game(db, game_name="CTFakeTeamGame")
    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": game.game_id, "new_team_id": 999999},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_change_team_not_real_game(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="CTFakeGame")
    team = await create_test_team(db, team_name="CTFakeGameTeam")
    response = await client.patch(
        f"/players/{player.player_id}/changeTeam",
        json={"game_id": 999999, "new_team_id": team.team_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гри не існує" in response.json()["detail"].lower()
    await db.rollback()

# PATCH /players/{player_id}/promote - підвищити гравця до командира та понизити колишнього командира(Вимагає прав адміна)
async def test_player_promote(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    p1 = await create_test_player(db, nickname="Promotee")
    p2 = await create_test_player(db, nickname="OldCap")
    team = await create_test_team(db)
    game = await create_test_game(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, p1.player_id, gt.game_team_id, team_role="Player")
    tp2 = await create_test_team_player(db, p2.player_id, gt.game_team_id, team_role="Captain")

    response = await client.patch(
        f"/players/{p1.player_id}/promote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == p1.player_id
    assert data["role"] == "Captain"
    assert tp1.team_role == "Captain"
    assert tp2.team_role == "Player"
    assert data["team_id"] == team.team_id
    assert data["game_id"] == game.game_id
    assert data["nickname"] == p1.nickname
    assert data["team_name"] == team.team_name
    assert data["game_name"] == game.game_name
    await db.rollback()

async def test_player_promote_fake_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.patch("/players/1/promote", json={"team_id": 1, "game_id": 1}, headers={"x-api-key": fake_api_key})
    assert response.status_code == 403

async def test_player_promote_no_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.patch("/players/1/promote", json={"team_id": 1, "game_id": 1})
    assert response.status_code == 401

async def test_player_promote_no_rights(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.patch("/players/1/promote", json={"team_id": 1, "game_id": 1}, headers={"x-api-key": api_key})
    assert response.status_code == 403
    await db.rollback()

async def test_player_promote_not_real_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    p1 = await create_test_player(db, nickname="Promotee")
    p2 = await create_test_player(db, nickname="OldCap")
    team = await create_test_team(db)
    game = await create_test_game(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, p1.player_id, gt.game_team_id, team_role="Player")
    tp2 = await create_test_team_player(db, p2.player_id, gt.game_team_id, team_role="Captain")
    response = await client.patch(
        "/players/99999/promote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гравця не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_promote_player_not_in_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="PromNotInTeam")
    team = await create_test_team(db)
    game = await create_test_game(db)
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.patch(
        f"/players/{player.player_id}/promote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    assert "гравець не в команді" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_promote_not_real_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db)
    game = await create_test_game(db)
    response = await client.patch(
        f"/players/{player.player_id}/promote",
        json={"team_id": 999999, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_promote_not_real_game(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db)
    team = await create_test_team(db)
    response = await client.patch(
        f"/players/{player.player_id}/promote",
        json={"team_id": team.team_id, "game_id": 999999},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "гри не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_promote_already_capitan(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="AlreadyCap")
    team = await create_test_team(db)
    game = await create_test_game(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp2 = await create_test_team_player(db, player.player_id, gt.game_team_id, team_role="Captain")
    response = await client.patch(
        f"/players/{player.player_id}/promote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    assert "гравець вже є капітаном" in response.json()["detail"].lower()
    await db.rollback()

# PATCH /players/{player_id}/demote - понизити гравця з командира (Вимагає прав адміна)
async def test_player_demote(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="Demotee")
    team = await create_test_team(db)
    game = await create_test_game(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = await create_test_team_player(db, player.player_id, gt.game_team_id, team_role="Captain")

    response = await client.patch(
        f"/players/{player.player_id}/demote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["role"] == "Player"
    assert tp.team_role == "Player"
    assert data["team_id"] == team.team_id
    assert data["game_id"] == game.game_id
    assert data["nickname"] == player.nickname
    assert data["team_name"] == team.team_name
    assert data["game_name"] == game.game_name
    await db.rollback()

async def test_player_demote_fake_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.patch("/players/1/demote", json={"team_id": 1, "game_id": 1}, headers={"x-api-key": fake_api_key})
    assert response.status_code == 403

async def test_player_demote_no_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.patch("/players/1/demote", json={"team_id": 1, "game_id": 1})
    assert response.status_code == 401

async def test_player_demote_no_rights(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.patch("/players/1/demote", json={"team_id": 1, "game_id": 1}, headers={"x-api-key": api_key})
    assert response.status_code == 403
    await db.rollback()

async def test_player_demote_not_real_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.patch("/players/999999/demote", json={"team_id": 1, "game_id": 1}, headers={"x-api-key": api_key})
    assert response.status_code == 404
    await db.rollback()

async def test_player_demote_player_not_in_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db)
    team = await create_test_team(db)
    game = await create_test_game(db)
    await create_test_game_team(db, team.team_id, game.game_id)
    response = await client.patch(
        f"/players/{player.player_id}/demote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    assert "гравець не в команді" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_demote_not_real_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db)
    game = await create_test_game(db)
    response = await client.patch(
        f"/players/{player.player_id}/demote",
        json={"team_id": 999999, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_player_demote_not_real_game(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db)
    team = await create_test_team(db)
    response = await client.patch(
        f"/players/{player.player_id}/demote",
        json={"team_id": team.team_id, "game_id": 999999},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 404
    await db.rollback()

async def test_player_demote_not_capitan(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="NotCap")
    team = await create_test_team(db)
    game = await create_test_game(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp = tp = await create_test_team_player(db, player.player_id, gt.game_team_id, team_role="Player")

    response = await client.patch(
        f"/players/{player.player_id}/demote",
        json={"team_id": team.team_id, "game_id": game.game_id},
        headers={"x-api-key": api_key}
    )
    assert response.status_code == 409
    assert "гравець не є капітаном" in response.json()["detail"].lower()
    await db.rollback()

# DELETE /players/{player_id} - видалити гравця (Вимагає прав адміна)
async def test_delete_player(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    player = await create_test_player(db, nickname="DeleteGuy")
    response = await client.delete(f"/players/{player.player_id}", headers={"x-api-key": api_key})
    assert response.status_code == 200
    data = response.json()
    assert data["player_id"] == player.player_id
    assert data["nickname"] == "DeleteGuy"
    res = await db.execute(select(Player).where(Player.player_id == player.player_id))
    assert res.scalar_one_or_none() is None
    await db.rollback()

async def test_delete_player_fake_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.delete("/players/1", headers={"x-api-key": fake_api_key})
    assert response.status_code == 403

async def test_delete_player_no_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.delete("/players/1")
    assert response.status_code == 401

async def test_delete_player_no_rights(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.delete("/players/1", headers={"x-api-key": api_key})
    assert response.status_code == 403
    await db.rollback()
