from datetime import datetime
from typing import Annotated, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Header, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from dbService import getdb
from models.Tournament import TournamentStatus
from schemas.tournament import TournamentCreateRequest, TournamentFullResponse
from services.rights_checker import check_admin_rights
from services.tournament_service import TournamentService
from schemas import TournamentAndOrginizerCreate
from schemas.tournament import *

tournament_service = TournamentService()

router = APIRouter()


@router.post(
    "/tournaments/",
    response_model=TournamentFullResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tournaments"],
)
async def create_tournament(
    payload: TournamentCreateRequest,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await tournament_service.create_tournament(db, payload)


@router.patch("/tournaments/{tournament_id}/start", tags=["Tournaments"])
async def start_tournament(
    tournament_id: int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await tournament_service.start_tournament(db, tournament_id)


@router.delete("/tournaments/{tournament_id}", tags=["Tournaments"])
async def delete_tournament(
    tournament_id: int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    return await tournament_service.delete_cancelled_tournament(db, tournament_id)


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
    return await tournament_service.search_tournaments(
        db, q, game_id, status, date_from, limit, offset
    )


@router.get("/analytics/tournaments/financial", tags=["Analytics"])
async def get_games_financial_analytics(
    db: AsyncSession = Depends(getdb),
):
    return await tournament_service.get_financial_analytics(db)

@router.post("/tournaments/newAndOrginizer")
async def createOrgAndTour(
    data:TournamentAndOrginizerCreate,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db:AsyncSession=Depends(getdb)
):
    await check_admin_rights(db,x_api_key)
    return await tournament_service.create_with_orginizer(db, data)


@router.post("/tournaments/{tournament_id}/signUpTeams", tags=["Tournaments"])
async def sign_up_teams(
    tournament_id: int,
    data: SignUpTeamsIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    await tournament_service.sign_up_teams(db, tournament_id, data)


@router.post("/tournaments/{tournament_id}/setPlace", tags=["Tournaments"])
async def set_place(
    tournament_id: int,
    data: SetPlaceIn,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb),
):
    await check_admin_rights(db, x_api_key)
    await tournament_service.set_place(db, tournament_id, data)