from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from dbService import getdb
from sqlalchemy import select, func
from decimal import Decimal
from models import Player, Orginizer, Tournament, Sponsor
from schemas import OrgTourPost

router = APIRouter()

@router.get("/testdb")
async def testdb(db: AsyncSession = Depends(getdb)):
    querry = select(Player).where(Player.nickname.ilike('a%'))
    res = await db.execute(querry)
    return res.scalars().all()