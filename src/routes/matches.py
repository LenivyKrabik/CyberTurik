from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from dbService import getdb
from schemas.matches import CreateMatchIn, CreateMatchOut, MatchOut, SetMatchWinnerIn
from services.matches_service import MatchesService
from services.rights_checker import check_admin_rights

matches_service = MatchesService()

router = APIRouter(prefix="/matches", tags=["Matches"])


@router.get("/{match_id}", response_model=MatchOut)
async def get_match(
    match_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await matches_service.get_match(db, match_id)


@router.post("/new", response_model=CreateMatchOut)
async def new_match(
    match_data: CreateMatchIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await matches_service.create_match(db, match_data)


@router.patch("/{match_id}/start", response_model=CreateMatchOut)
async def start_match(
    match_id: int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await matches_service.start_match(db, match_id)


@router.post("/{match_id}/winner", response_model=MatchOut)
async def set_match_winner(
    match_id: int,
    winner_data: SetMatchWinnerIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await matches_service.set_match_winner(db, match_id, winner_data)


@router.patch("/{match_id}/cancel", response_model=MatchOut)
async def cancel_match(
    match_id: int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await matches_service.cancel_match(db, match_id)

