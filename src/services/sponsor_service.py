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
            db.delete(spr)
            db.commit()
            return spr
        except IntegrityError as e:
            db.rollback()
            raise HTTPException(status_code=409) from e