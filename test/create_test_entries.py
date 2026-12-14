from sqlalchemy.ext.asyncio import AsyncSession

from models.Game import Game, GameGenre
from models.ApiKey import ApiKey
from models.Team import Team, CountryEnum
from models.GameTeam import GameTeam

async def create_test_game(db: AsyncSession,
                           game_name: str = "Test Game",
                           game_genre: GameGenre = "other"
                           ):
    test_game = Game(
        game_name = game_name,
        game_genre = game_genre
    )

    db.add(test_game)
    await db.flush()
    await db.refresh(test_game)
    return test_game

async def create_test_team(db: AsyncSession,
                            team_name: str = "Test team",
                            country: CountryEnum = "Other"
                            ):
    test_team = Team(
        team_name = team_name,
        country = country
    )

    db.add(test_team)
    await db.flush()
    await db.refresh(test_team)
    return test_team

async def create_test_game_team(db: AsyncSession,
                                team_id: int,
                                game_id: int
                                ):
    test_game_team = GameTeam(
        team_id = team_id,
        game_id = game_id
    )
    db.add(test_game_team)
    await db.flush()
    await db.refresh(test_game_team)
    return test_game_team


async def create_admin_api_key(db:AsyncSession):
    api_key = ApiKey(rights="admin")
    db.add(api_key)
    await db.flush()
    await db.refresh(api_key)
    return str(api_key.api_key)

async def create_regular_api_key(db:AsyncSession):
    api_key = ApiKey(rights="regular")
    db.add(api_key)
    await db.flush()
    await db.refresh(api_key)
    return str(api_key.api_key)