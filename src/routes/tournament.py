from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from dbService import getdb
from models.Tournament import TournamentStatus
from schemas.tournament import TournamentCreateRequest, TournamentFullResponse, TournamentAndOrginizerCreate
from services.tournament_service import TournamentService

router = APIRouter()


@router.post(
    "/tournaments/",
    response_model=TournamentFullResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tournaments"],
)
async def create_tournament(
    payload: TournamentCreateRequest,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).create_tournament(payload)


@router.patch("/tournaments/{tournament_id}/start", tags=["Tournaments"])
async def start_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).start_tournament(tournament_id)


@router.delete("/tournaments/{tournament_id}", tags=["Tournaments"])
async def delete_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).delete_cancelled_tournament(tournament_id)


@router.get("/tournaments/search", tags=["Tournaments"])
async def search_tournaments(
    q: Optional[str] = Query(None, min_length=1, description="Пошук за назвою"),
    game_id: Optional[int] = Query(None, description="Фільтр за ID гри"),
    status: Optional[TournamentStatus] = Query(None, description="Фільтр за статусом"),
    date_from: Optional[datetime] = Query(None, description="Турніри починаючи з дати"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).search_tournaments(
        q, game_id, status, date_from, limit, offset
    )


@router.get("/analytics/tournaments/financial", tags=["Analytics"])
async def get_games_financial_analytics(
    db: AsyncSession = Depends(getdb),
):
    return await TournamentService(db).get_financial_analytics()

@router.post("/tournaments/newAndOrginizer")
async def createOrgAndTour(data:TournamentAndOrginizerCreate,db:AsyncSession=Depends(getdb)):
    return await TournamentService(db).create_with_orginizer(db,data)