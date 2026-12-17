from sqlalchemy.ext.asyncio import AsyncSession
from models.Sponsor import *
from repositories.sponsor import SponsorRepository
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, DataError

class SponsorService:
    async def update_budget(self,db:AsyncSession,sponsor_id:int,budget):
        if budget<0:
            raise HTTPException(status_code=400)
        spr=await SponsorRepository.get_sponsor_patch(db,sponsor_id)
        if spr is None:
            raise HTTPException(status_code=404)
        spr.budget=budget
        await db.commit()
        await db.refresh(spr)
        return spr
    async def remove_sponsor(self,db:AsyncSession,sponsor_id:int):
        try:
            spr=await SponsorRepository.get_delete_sponsor(db,sponsor_id)
            if spr is None:
                raise HTTPException(status_code=404)
            await db.delete(spr)
            await db.commit()
            return spr
        except IntegrityError as e:
            await db.rollback()
            raise HTTPException(status_code=409) from e
    async def sponsor_org_analytic(self,db:AsyncSession):
        sprs=await SponsorRepository.get_sponsor_orginizer_analytics(db)
        if len(sprs)==0:
            raise HTTPException(status_code=404)
        return sprs
    async def sponsor_filter(self,db:AsyncSession,min_budget:Decimal,limit:int):
        sprs=await SponsorRepository.get_sponsor_by_min_budget(db,min_budget,limit)
        if len(sprs)==0:
            raise HTTPException(status_code=404)
        return sprs