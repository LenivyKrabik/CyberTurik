from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from dbService import getdb
from sqlalchemy import select, func
from decimal import Decimal
from models import Sponsor
from services.sponsor_service import SponsorService
from typing import Annotated
from uuid import UUID
from services.rights_checker import check_admin_rights

sponsServ=SponsorService()

router=APIRouter(prefix="/sponsor",tags=["Sponsor"])

@router.patch("/{sponsor_id}/budget")
async def updateBudget(
    sponsor_id:int,
    budget:Decimal,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db:AsyncSession=Depends(getdb)
):
    await check_admin_rights(db,x_api_key)
    return await sponsServ.update_budget(db,sponsor_id,budget)

@router.delete("/{sponsor_id}")
async def removeSponsor(
    sponsor_id:int,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db:AsyncSession=Depends(getdb)
):
    await check_admin_rights(db,x_api_key)
    return await sponsServ.remove_sponsor(db,sponsor_id)

@router.get("/analytics/orginizer")
async def orginizerAnalytics(db:AsyncSession=Depends(getdb)):
    return await sponsServ.sponsor_org_analytic(db)

@router.get("/filter")
async def sponsorFilter(
    min_budget:Decimal=Decimal("0"),
    limit:int=20,
    db:AsyncSession=Depends(getdb)
):
    return await sponsServ.sponsor_filter(db,min_budget,limit)