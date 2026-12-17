from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession
from dbService import getdb
from typing import Annotated
from uuid import UUID
from services.games_service import GamesService, GameGenre
from schemas.games import CreateGameIn, CreateGameOut
from services.rights_checker import check_admin_rights

games_service = GamesService()

router = APIRouter(prefix="/games", tags=["Games"])

@router.get("/")
async def getGames(
    name: str = "",
    genre: GameGenre | None = None,
    limit: Annotated[int, Query(gt=0, le=10000)] = 20,
    offset: Annotated[int, Query(gt=0, le=10000)] = 0,
    db: AsyncSession = Depends(getdb)
    ):
    return {"games" : await games_service.search_games(db, name, genre, limit, offset)}

@router.get("/teams/{game_id}")
async def getGameTeams(
    game_id: int,
    limit: Annotated[int, Query(gt=0, le=10000)] = 20,
    offset: Annotated[int, Query(gt=0, le=10000)] = 0,
    db: AsyncSession = Depends(getdb)
    ):
    return {"teams" : await games_service.get_game_teams(db, game_id, limit, offset)}

@router.get("/{game_id}")
async def getGameInfo(
    game_id: int,
    db: AsyncSession = Depends(getdb)
    ):
    return await games_service.get_game_info(db, game_id)

@router.post("/new", response_model=CreateGameOut)
async def addNewGame(
    game_data: CreateGameIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb)
):
    await check_admin_rights(db, x_api_key)
    return await games_service.create_game(db, game_data)
