from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from test.create_test_entries import *
from models.Team import Team
from sqlalchemy import select, func
from test.integration.test_game_endpoints import game_obj_to_dict

def team_obj_to_dict(obj:Team):
    return {
        "team_id": obj.team_id,
        "team_name": obj.team_name,
        "country": obj.country

    }

fake_api_key = "56e3eac6-38ca-6767-87b1-58c1b52d2f05"

# /teams
async def test_search_teams_basic(client: AsyncClient, db:AsyncSession):
    test_team = await create_test_team(db)
    expected_dict = team_obj_to_dict(test_team)

    response = await client.get("/teams/?limit=10000")
    assert response.status_code == 200
    teams = response.json()
    assert len(teams["teams"]) != 0
    assert expected_dict in teams["teams"]
    await db.rollback()

async def test_search_teams_all_querries(client: AsyncClient, db:AsyncSession):
    test_team1 = await create_test_team(db, "Test team 1", "Other")
    test_team2 = await create_test_team(db, "Test Team 2", "Other")
    expected_dict = team_obj_to_dict(test_team2)
    response = await client.get("/teams/?limit=10000&offset=1&name=team&country=Other")

    assert response.status_code == 200
    teams = response.json()
    assert len(teams["teams"]) != 0
    assert expected_dict in teams["teams"]
    await db.rollback()


async def test_search_teams_offset_bigger_than_int_64(client: AsyncClient):
    response = await client.get("/teams/?offset=999999999999999999999999999999")

    assert response.status_code == 422

async def test_search_teams_offset_too_big(client: AsyncClient, db:AsyncSession):
    request = select(func.count(Team.team_name))
    teams_count = await db.execute(request)
    response = await client.get(f"/teams/?offset={teams_count.scalar_one()+1}")

    assert response.status_code == 406

# /teams/{team_id}
async def test_get_team_info_more_than_one_game(client: AsyncClient, db:AsyncSession):
    test_team = await create_test_team(db)
    test_game1 = await create_test_game(db, "Test Game 1")
    test_game2 = await create_test_game(db, "Test Game 2")
    test_game_team1 = await create_test_game_team(db, test_team.team_id, test_game1.game_id)
    test_game_team1 = await create_test_game_team(db, test_team.team_id, test_game2.game_id)
    response = await client.get(f"/teams/{test_team.team_id}")

    assert response.status_code == 200
    info = response.json()
    assert test_team.team_id == info["team_id"]
    assert test_team.team_name == info["team_name"]
    assert test_team.country == info["country"]

    assert game_obj_to_dict(test_game1) in info["games"]
    assert game_obj_to_dict(test_game2) in info["games"]
    assert len(info["games"]) == 2

    await db.rollback()


async def test_get_team_info_one_game(client: AsyncClient, db:AsyncSession):
    test_team = await create_test_team(db)
    test_game1 = await create_test_game(db, "Test Game 1")
    test_game_team1 = await create_test_game_team(db, test_team.team_id, test_game1.game_id)
    response = await client.get(f"/teams/{test_team.team_id}")

    assert response.status_code == 200
    info = response.json()
    assert test_team.team_id == info["team_id"]
    assert test_team.team_name == info["team_name"]
    assert test_team.country == info["country"]

    assert game_obj_to_dict(test_game1) in info["games"]
    assert len(info["games"]) == 1

    await db.rollback()

async def test_get_team_info_no_games(client: AsyncClient, db:AsyncSession):
    test_team = await create_test_team(db)
    response = await client.get(f"/teams/{test_team.team_id}")

    assert response.status_code == 200
    info = response.json()
    assert test_team.team_id == info["team_id"]
    assert test_team.team_name == info["team_name"]
    assert test_team.country == info["country"]
    assert len(info["games"]) == 0

    await db.rollback()

async def test_get_team_info_not_real_team(client: AsyncClient):
    response = await client.get(f"/teams/69420")

    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()

async def test_get_team_info_not_number_id(client: AsyncClient):
    response = await client.get(f"/teams/trus-me-dude")

    assert response.status_code == 422

# /teams/{team_id}/{game_id}

async def test_get_game_team_info(client: AsyncClient, db:AsyncSession):
    player1 = await create_test_player(db, nickname="Test1")
    player2 = await create_test_player(db, nickname="Test2")
    game = await create_test_game(db)
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, player1.player_id, gt.game_team_id)
    tp2 = await create_test_team_player(db, player2.player_id, gt.game_team_id)

    response  = await client.get(f"/teams/{team.team_id}/{game.game_id}")

    assert response.status_code == 200
    ans = response.json()
    assert ans["team_id"] == team.team_id
    assert ans["team_name"] == team.team_name
    assert ans["game_id"] == game.game_id
    assert ans["game_name"] == game.game_name
    assert {
          "player_id": player1.player_id,
          "nickname": player1.nickname,
          "role": tp1.team_role.value,
          "join_date": str(tp1.join_date)
        } in ans["players"]
    assert {
              "player_id": player2.player_id,
              "nickname": player2.nickname,
              "role": tp2.team_role.value,
              "join_date": str(tp2.join_date)
            } in ans["players"]

    await db.rollback()

async def test_get_game_team_info_no_players(client: AsyncClient, db:AsyncSession):
    game = await create_test_game(db)
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)

    response  = await client.get(f"/teams/{team.team_id}/{game.game_id}")

    assert response.status_code == 406
    assert "команда не приймає участі у цій грі" in response.json()["detail"].lower()

    await db.rollback()

async def test_get_game_team_info_one_player(client: AsyncClient, db:AsyncSession):
    player1 = await create_test_player(db, nickname="Test1")
    game = await create_test_game(db)
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, player1.player_id, gt.game_team_id)

    response  = await client.get(f"/teams/{team.team_id}/{game.game_id}")

    assert response.status_code == 200
    ans = response.json()
    assert ans["team_id"] == team.team_id
    assert ans["team_name"] == team.team_name
    assert ans["game_id"] == game.game_id
    assert ans["game_name"] == game.game_name
    assert {
            "player_id": player1.player_id,
            "nickname": player1.nickname,
            "role": tp1.team_role.value,
            "join_date": str(tp1.join_date)
        } in ans["players"]

    await db.rollback()

async def test_get_game_team_info_not_real_team(client: AsyncClient, db:AsyncSession):
    game = await create_test_game(db)
    response = await client.get(f"/teams/42069/{game.game_id}")

    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()

    await db.rollback()

async def test_get_game_team_info_not_id_team_id(client: AsyncClient, db:AsyncSession):
    game = await create_test_game(db)
    response = await client.get(f"/teams/Navi/{game.game_id}")

    assert response.status_code == 422

    await db.rollback()

async def test_get_game_team_info_not_real_game(client: AsyncClient, db:AsyncSession):
    player1 = await create_test_player(db, nickname="Test1")
    player2 = await create_test_player(db, nickname="Test2")
    game = await create_test_game(db)
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, player1.player_id, gt.game_team_id)
    tp2 = await create_test_team_player(db, player2.player_id, gt.game_team_id)

    response  = await client.get(f"/teams/{team.team_id}/{game.game_id+1}")

    assert response.status_code == 404
    assert "гри не існує" in response.json()["detail"].lower()

    await db.rollback()

async def test_get_game_team_info_not_id_game_id(client: AsyncClient, db:AsyncSession):
    player1 = await create_test_player(db, nickname="Test1")
    player2 = await create_test_player(db, nickname="Test2")
    game = await create_test_game(db)
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, player1.player_id, gt.game_team_id)
    tp2 = await create_test_team_player(db, player2.player_id, gt.game_team_id)

    response  = await client.get(f"/teams/{team.team_id}/Csochka2")

    assert response.status_code == 422

    await db.rollback()

async def test_get_game_team_info_team_not_in_game(client: AsyncClient, db:AsyncSession):
    player1 = await create_test_player(db, nickname="Test1")
    player2 = await create_test_player(db, nickname="Test2")
    game = await create_test_game(db, "Test Game 1")
    game2 = await create_test_game(db, "Test Game 2")
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, player1.player_id, gt.game_team_id)
    tp2 = await create_test_team_player(db, player2.player_id, gt.game_team_id)

    response  = await client.get(f"/teams/{team.team_id}/{game2.game_id}")

    assert response.status_code == 406
    assert "команда не приймає участі у цій грі" in response.json()["detail"].lower()

    await db.rollback()

async def test_get_game_team_info_no_active_players(client: AsyncClient, db:AsyncSession):
    player1 = await create_test_player(db, nickname="Test1")
    player2 = await create_test_player(db, nickname="Test2")
    game = await create_test_game(db)
    team = await create_test_team(db)
    gt = await create_test_game_team(db, team.team_id, game.game_id)
    tp1 = await create_test_team_player(db, player1.player_id, gt.game_team_id, leave_date=date.today())
    tp2 = await create_test_team_player(db, player2.player_id, gt.game_team_id, leave_date=date.today())

    response  = await client.get(f"/teams/{team.team_id}/{game.game_id}")

    assert response.status_code == 406
    assert "команда не приймає участі у цій грі" in response.json()["detail"].lower()

    await db.rollback()

# POST /teams/newteam

async def test_create_team(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Other"
                },
            headers={"x-api-key":api_key}
            )
    assert response.status_code == 200
    res_team = response.json()
    query = select(Team).where(Team.team_name == "Test Team")
    db_team = (await db.execute(query)).scalar_one_or_none()

    assert db_team is not None
    assert res_team == team_obj_to_dict(db_team)
    await db.rollback()

async def test_create_team_no_rights(client: AsyncClient, db:AsyncSession):
    api_key = await create_regular_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Other"
                },
            headers={"x-api-key":api_key}
            )

    assert response.status_code == 403
    await db.rollback()

async def test_create_team_no_api_key(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Other"
                }
            )

    assert response.status_code == 401
    await db.rollback()

async def test_create_team_fake_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Other"
                },
            headers={"x-api-key":fake_api_key}
            )

    assert response.status_code == 403

async def test_create_team_not_api_key(client: AsyncClient, db:AsyncSession):
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Other"
                },
            headers={"x-api-key":"trust-me-bro"}
            )

    assert response.status_code == 422

async def test_create_team_empty_name(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":" ",
                "team_country": "Other"
                },
            headers={"x-api-key":api_key}
            )

    assert response.status_code == 422
    assert "назва не може бути порожньою" in response.json()["detail"].lower()
    await db.rollback()

async def test_create_team_name_with_spaces(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    name = "     Test Team     "
    response = await client.post("/teams/new",
            json={
                "team_name":name,
                "team_country": "Other"
                },
            headers={"x-api-key":api_key}
            )

    assert response.status_code == 200
    res_team = response.json()
    db_team = (await db.execute(select(Team).where(Team.team_name == "Test Team"))).scalar_one_or_none()

    assert res_team == team_obj_to_dict(db_team)
    assert res_team["team_name"] == name.strip()
    await db.rollback()

async def test_create_team_no_country(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                },
            headers={"x-api-key":api_key}
            )

    assert response.status_code == 422
    await db.rollback()

async def test_create_team_wrong_country(client: AsyncClient, db:AsyncSession):
    api_key = await create_admin_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Boobiesland"
                },
            headers={"x-api-key":api_key}
            )

    assert response.status_code == 422
    await db.rollback()

async def test_create_team_team_already_exist(client: AsyncClient, db:AsyncSession):
    team = await create_test_team(db, "Test Team", "Other")
    api_key = await create_admin_api_key(db)
    response = await client.post("/teams/new",
            json={
                "team_name":"Test Team",
                "team_country": "Other"
                },
            headers={"x-api-key":api_key}
            )

    assert response.status_code == 409
    assert "команда вже існує" in response.json()["detail"].lower()
    await db.rollback()

#/teams/{team_id}/newGame

async def test_create_game_team(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 200

    gt = (await db.execute(select(GameTeam).where(GameTeam.game_id == g.game_id, GameTeam.team_id == t.team_id))).scalars().all()
    assert len(gt)==1
    gt_id = gt[0].game_team_id

    tp1 = (await db.execute(select(TeamPlayer).where(TeamPlayer.player_id == p1.player_id, TeamPlayer.game_team_id == gt_id))).scalars().all()
    assert len(tp1)==1
    tp1 = tp1[0]
    assert tp1.team_role == "Player"
    assert tp1.join_date == date.today()
    assert tp1.leave_date is None

    tp2 = (await db.execute(select(TeamPlayer).where(TeamPlayer.player_id == p2.player_id, TeamPlayer.game_team_id == gt_id))).scalars().all()
    assert len(tp2)==1
    tp2 = tp2[0]
    assert tp2.team_role == "Captain"
    assert tp2.join_date == date(2022, 6, 9)
    assert tp2.leave_date is None

    await db.rollback()

async def test_create_game_team_no_api_key(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 })

    assert response.status_code == 401
    await db.rollback()

async def test_create_game_team_fake_api_key(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":fake_api_key})

    assert response.status_code == 403
    await db.rollback()

async def test_create_game_team_no_rights(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_regular_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 403
    await db.rollback()

async def test_create_game_team_giberish_api_key(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":"trust-me-bro"})

    assert response.status_code == 422
    await db.rollback()

async def test_create_game_team_no_team(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams//newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 404
    await db.rollback()

async def test_create_game_team_no_game(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 422
    await db.rollback()

async def test_create_game_team_zero_player(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : []
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 422
    await db.rollback()

async def test_create_game_team_team_played_this_games_before(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)

    gt = await create_test_game_team(db, t.team_id, g.game_id)


    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 409
    await db.rollback()

async def test_create_game_team_not_real_team(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id+1}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 404
    assert "команди не існує" in response.json()["detail"].lower()

    await db.rollback()

async def test_create_game_team_not_real_game(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id+1,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p2.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 404
    assert "гри не існує" in response.json()["detail"].lower()

    await db.rollback()

async def test_create_game_team_not_real_player(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id+2,
                                     },
                                     {
                                         "player_id" : p2.player_id+3,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 404
    assert "гравця не існує" in response.json()["detail"].lower()
    await db.rollback()

async def test_create_game_team_duplicate_player(client: AsyncClient, db:AsyncSession):
    p1 = await create_test_player(db, "Test1")
    p2 = await create_test_player(db, "Test2")
    t = await create_test_team(db)
    g= await create_test_game(db)
    api_key = await create_admin_api_key(db)
    response = await client.post(f"/teams/{t.team_id}/newGame",
                                 json={
                                     "game_id" : g.game_id,
                                     "players" : [{
                                         "player_id" : p1.player_id,
                                     },
                                     {
                                         "player_id" : p1.player_id,
                                         "role" : "Captain",
                                         "join_date" : str(date(2022, 6, 9))
                                     }]
                                 },
                                 headers={"x-api-key":api_key})

    assert response.status_code == 422
    assert "гравці повторюються" in response.json()["detail"].lower()
    await db.rollback()