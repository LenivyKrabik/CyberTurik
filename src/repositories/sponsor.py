from models.Sponsor import *
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from array import array
class SponsorRepository:
    @staticmethod
    async def get_sponsor_patch(db:AsyncSession,sponsor_id:int):
        query=select(Sponsor).where(Sponsor.sponsor_id==sponsor_id).with_for_update()
        res=await db.execute(query)
        return res.scalar_one_or_none()
    @staticmethod
    async def get_delete_sponsor(db:AsyncSession,sponsor_id:int):
        query=select(Sponsor).where(Sponsor.sponsor_id==sponsor_id)
        res=await db.execute(query)
        return res.scalar_one_or_none()
