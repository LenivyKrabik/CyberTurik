from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from dbService import getdb
from models.Tournament import TournamentStatus
from schemas.tournament import TournamentCreateRequest, TournamentFullResponse
from services.tournament_service import TournamentService

router = APIRouter(tags=["Tournaments & Analytics"])


@router.post(
    "/tournaments/new",
    response_model=TournamentFullResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tournament(
    payload: TournamentCreateRequest,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).create_tournament(payload)


@router.patch("/tournaments/{tournament_id}/status")
async def start_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).start_tournament(tournament_id)


@router.delete("/tournaments/{tournament_id}")
async def delete_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).delete_cancelled_tournament(tournament_id)


@router.get("/tournaments/active/{game_name}")
async def get_tournaments_by_game(
    game_name: str,
    status: TournamentStatus = Query(TournamentStatus.HAPPENING),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).list_by_game(game_name, status, limit, offset)


@router.get("/tournaments")
async def search_tournaments(
    q: Optional[str] = Query(None, min_length=1),
    date_from: Optional[datetime] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).search_tournaments(q, date_from, limit, offset)


@router.get("/analitics/games-financial")
async def get_games_financial_analytics(
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).get_financial_analytics()
