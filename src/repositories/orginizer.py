from models.Orginizer import *
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from sqlalchemy import select
from array import array
from schemas.tournament import OrginizerCreate
class orginizerRepository:
    @staticmethod
    async def get_all(db:AsyncSession):
        query=select(Orginizer)
        res=await db.execute(query)
        return res.scalars().all()
    @staticmethod
    async def get_by_name(db:AsyncSession,orginizer_name:str):
        query=select(Orginizer).where(Orginizer.orginizer_name==orginizer_name)
        res=await db.execute(query)
        return res.scalar_one_or_none()
    @staticmethod
    async def get_last_activity(db:AsyncSession,orginizer_name:str):
        query=select(Orginizer.orginizer_name,Tournament.start_date).join(
            Tournament, Orginizer.orginizer_id==Tournament.orginizer_id
        ).where(
            Orginizer.orginizer_name==orginizer_name
        ).order_by(
            Tournament.start_date.desc()
        ).limit(1)
        res=await db.execute(query)
        return res.scalar_one_or_none()
    @staticmethod
    async def new_orginizer(db:AsyncSession,data:OrginizerCreate):
        new_org=Orginizer(
            orginizer_name=data.orginizer_name
        )
        db.add(new_org)
        await db.flush()
        return new_org