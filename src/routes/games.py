from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dbService import getdb

from services.games_service import GamesService, GameGenre
from schemas.games import CreateGameIn, CreateGameOut

games_service = GamesService()

router = APIRouter(prefix="/games", tags=["Games"])

@router.get("/")
async def getGames(
    name: str = "",
    genre: GameGenre | None = None,
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(getdb)
    ):
    return {"games" : await games_service.search_games(db, name, genre, limit, offset)}

@router.get("/teams/{game_name}")
async def getGameTeams(
    game_name: str,
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(getdb)
    ):
    return {"teams" : await games_service.get_game_teams(db, game_name, limit, offset)}

@router.post("/new", response_model=CreateGameOut)
async def addNewGame(
    game_data: CreateGameIn,
    db: AsyncSession = Depends(getdb)
):
    return await games_service.create_game(db, game_data)
