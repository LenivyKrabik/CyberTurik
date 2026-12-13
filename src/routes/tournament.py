from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from dbService import getdb
from models.Tournament import TournamentStatus
from schemas.tournament import TournamentCreateRequest, TournamentFullResponse
from services.tournament_service import TournamentService

router = APIRouter(prefix="/tournaments", tags=["Tournaments"])


@router.post(
    "/",
    response_model=TournamentFullResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tournament(
    payload: TournamentCreateRequest,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).create_tournament(payload)


@router.patch("/{tournament_id}/start")
async def start_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).start_tournament(tournament_id)


@router.delete("/{tournament_id}")
async def delete_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).delete_cancelled_tournament(tournament_id)


@router.get("/by-game/{game_id}")
async def get_tournaments_by_game(
    game_id: int,
    status: TournamentStatus = Query(TournamentStatus.PLANNED),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).list_by_game(game_id, status, limit, offset)


@router.get("/search")
async def search_tournaments(
    q: str = Query(..., min_length=1),
    date_from: Optional[datetime] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).search_tournaments(q, date_from, limit, offset)


@router.get("/analytics/financial")
async def get_games_financial_analytics(
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).get_financial_analytics()
