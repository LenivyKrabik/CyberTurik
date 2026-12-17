from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from dbService import getdb
from typing import Annotated
from uuid import UUID
from services.games_service import GamesService
from services.rights_checker import check_admin_rights

games_service = GamesService()

router = APIRouter(prefix="/analitics", tags=["Analitics"])

@router.get("/games/activity")
async def getGames(
    x_api_key: Annotated[UUID | None, Header()] = None,
    db: AsyncSession = Depends(getdb)
    ):
    await check_admin_rights(db, x_api_key)
    return {"rankings" : await games_service.rank_games_activity(db)}
