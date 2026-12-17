from models.Sponsor import *
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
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
    @staticmethod
    async def get_sponsor_orginizer_analytics(db:AsyncSession):
        query=select(
            Orginizer.orginizer_id,
            Orginizer.orginizer_name,
            func.count(Sponsor.sponsor_id).label("sponsor_count"),
            func.sum(Sponsor.budget).label("total_budget"),
            func.avg(Sponsor.budget).label("average_budget")
        ).join(
            Tournament, Orginizer.orginizer_id==Tournament.orginizer_id
        ).join(
            Sponsor, Tournament.tournament_id==Sponsor.tournament_id
        ).group_by(
            Orginizer.orginizer_id, Orginizer.orginizer_name
        ).having(
            func.count(Sponsor.sponsor_id)>=2
        ).order_by(
            func.sum(Sponsor.budget).desc()
        )
        res=await db.execute(query)
        return res.scalars().all()
    @staticmethod
    async def get_sponsor_by_min_budget(db:AsyncSession,min_budget:Decimal,limit:int):
        query=select(Sponsor,Tournament.tournament_name).join(
            Tournament, Sponsor.tournament_id==Tournament.tournament_id
        ).where(Sponsor.budget>=min_budget).order_by(Sponsor.budget.desc()).limit(limit)
        res=await db.execute(query)
        return res.scalars().all()