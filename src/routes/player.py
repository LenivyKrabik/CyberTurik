from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from uuid import UUID

from dbService import getdb
from models.Base import CountryEnum
from schemas.player import (
    ChangeTeamIn,
    CreatePlayerIn,
    JoinTeamIn,
    PlayerTeamActionIn,
)
from services.player_service import PlayerService
from services.rights_checker import check_admin_rights

player_service = PlayerService()

router = APIRouter(prefix="/players", tags=["Players"])


@router.get("/")
async def getPlayers(
    nickname: Annotated[str | None, Query()] = None,
    country: Annotated[CountryEnum | None, Query()] = None,
    limit: Annotated[int, Query(gt=0, le=10000)] = 20,
    offset: Annotated[int, Query(ge=0, le=10000)] = 0,
    db: AsyncSession = Depends(getdb),
):
    return {"players": await player_service.search_players(db, nickname, country, limit, offset)}


@router.get("/{player_id}")
async def getPlayerInfo(
    player_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await player_service.get_player_info(db, player_id)


@router.post("/new")
async def addNewPlayer(
    player_data: CreatePlayerIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.create_player(db, player_data)


@router.post("/{player_id}/retire")
async def retirePlayer(
    player_id: int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.retire_player(db, player_id)


@router.post("/{player_id}/joinTeam")
async def joinTeam(
    player_id: int,
    data: JoinTeamIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.join_team(db, player_id, data)


@router.post("/{player_id}/leaveTeam")
async def leaveTeam(
    player_id: int,
    data: PlayerTeamActionIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.leave_team(db, player_id, data)


@router.patch("/{player_id}/changeTeam")
async def changeTeam(
    player_id: int,
    data: ChangeTeamIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.change_team(db, player_id, data)


@router.patch("/{player_id}/promote")
async def promotePlayer(
    player_id: int,
    data: PlayerTeamActionIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.promote_player(db, player_id, data)


@router.patch("/{player_id}/demote")
async def demotePlayer(
    player_id: int,
    data: PlayerTeamActionIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.demote_player(db, player_id, data)


@router.delete("/{player_id}")
async def deletePlayer(
    player_id: int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await player_service.delete_player(db, player_id)

