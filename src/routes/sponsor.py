from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from dbService import getdb
from sqlalchemy import select, func
from decimal import Decimal
from models import Sponsor
from schemas import OrgTourPost
from services.sponsor_service import SponsorService
sponsServ=SponsorService()
router=APIRouter(prefix="/sponsor",tags=["Sponsor"])
@router.patch("/{sponsor_id}/budget")
async def updateBudget(
    sponsor_id:int,
    budget:Decimal,
    db:AsyncSession=Depends(getdb)
):
    return await sponsServ.update_budget(db,sponsor_id,budget)
@router.delete("/{sponsor_id}")
async def removeSponsor(sponsor_id:int,db:AsyncSession=Depends(getdb)):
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