from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dbService import getdb

from sqlalchemy import select
from models import Player

router = APIRouter()

@router.get("/testdb")
async def testdb(db: AsyncSession = Depends(getdb)):
    querry = select(Player).where(Player.nickname.ilike('a%'))
    res = await db.execute(querry)
    return res.scalars().all()
