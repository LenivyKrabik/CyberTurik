from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession
from dbService import getdb
from typing import Annotated
from services.rights_checker import check_admin_rights
from models.Base import CountryEnum
from services.teams_service import TeamsService
from uuid import UUID
from schemas.teams import CreateTeamIn, NewTeamGameIn

teams_service = TeamsService()

router = APIRouter(prefix="/teams", tags=["Teams"])

@router.get("/")
async def getGames(
    name: Annotated[str | None, Query()] = "",
    country: Annotated[CountryEnum | None, Query()] = None,
    limit: Annotated[int, Query(gt=0, le=10000)] = 20,
    offset: Annotated[int, Query(gt=0, le=10000)] = 0,
    db: AsyncSession = Depends(getdb)
    ):
    return {"teams" : await teams_service.search_teams(db, name, country, limit, offset)}

@router.get("/{team_id}")
async def getInfo(
    team_id: int,
    db: AsyncSession = Depends(getdb)
    ):
    return await teams_service.get_team_info(db, team_id)

@router.get("/{team_id}/{game_id}/lastActive")
async def getGameTeamLastActive(
    team_id: int,
    game_id: int,
    db: AsyncSession = Depends(getdb)
    ):
    return await teams_service.get_last_active(db, team_id, game_id)

@router.get("/{team_id}/{game_id}")
async def getGameTeamInfo(
    team_id: int,
    game_id: int,
    db: AsyncSession = Depends(getdb)
    ):
    return await teams_service.get_game_team_info(db, team_id, game_id)

@router.post("/new")
async def addNewTeam(
    team_data: CreateTeamIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb)
    ):
    await check_admin_rights(db, x_api_key)
    return await teams_service.create_team(db, team_data)

@router.post("/{team_id}/newGame")
async def addNewGameToTeam(
    team_id: int,
    game_team_data: NewTeamGameIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb)
    ):
    await check_admin_rights(db, x_api_key)
    return await teams_service.create_game_team(db, team_id, game_team_data)
