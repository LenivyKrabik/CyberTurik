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

# @router.post("/orginizers/newAndTournament")
# async def createOrgAndTour(data:OrgTourPost,db: AsyncSession = Depends(getdb)):
#     try:
#         async with db.begin():
#             new_org=Orginizer(
#                 orginizer_name=data.orginizer_name
#             )
#             db.add(new_org)
#             await db.flush()
#             new_t=Tournament(
#                 orginizer_id=new_org.orginizer_id,
#                 game_id=data.game_id,
#                 tournament_name=data.tournament_name,
#                 start_date=data.start_date,
#                 status=data.status
#             )
#             db.add(new_t)
#             await db.flush()
#             return{
#                 "orginizer": {
#                     "orginizer_id": new_org.orginizer_id,
#                     "orginizer_name": new_org.orginizer_name
#                 },
#                 "tournament": {
#                     "tournament_id": new_t.tournament_id,
#                     "tournament_name": new_t.tournament_name,
#                     "game_id": new_t.game_id,
#                     "start_date": new_t.start_date,
#                     "status": new_t.status.value
#                 }
#             }
#     except IntegrityError:
#         raise HTTPException(status_code=409)

# @router.delete("/sponsors/{sponsor_id}")
# async def deleteSponsor(sponsor_id:int,db: AsyncSession = Depends(getdb)):
#     try:
#         async with db.begin():
#             query=select(Sponsor).where(Sponsor.sponsor_id==sponsor_id)
#             res=await db.execute(query)
#             spr=res.scalar_one_or_none()
#             if spr is None:
#                 raise HTTPException(status_code=404)
#             result={
#                 "sponsor_id":spr.sponsor_id,
#                 "sponsor_name":spr.sponsor_name,
#                 "budget":spr.budget
#             }
#             await db.delete(spr)
#         return{
#             "message":"deleted",
#             "data":result
#         }
#     except IntegrityError:
#         raise HTTPException(status_code=409)

# @router.patch("/sponsors/{sponsor_id}/budget")
# async def updateBudget(sponsor_id:int,budget:Decimal,db: AsyncSession = Depends(getdb)):
#     async with db.begin():
#         query=select(Sponsor).where(Sponsor.sponsor_id==sponsor_id).with_for_update()
#         res=await db.execute(query)
#         spr=res.scalar_one_or_none()
#         if spr is None:
#             raise HTTPException(status_code=404)
#         if budget<0:
#             raise HTTPException(status_code=400)
#         spr.budget=budget
#         await db.flush()
#         result={
#             "sponsor_id":spr.sponsor_id,
#             "sponsor_name":spr.sponsor_name,
#             "budget":spr.budget
#         }
#     return result

@router.get("/tournaments/{status}/list")
async def getTournamentsStatus(status:str,limit:int=20,db: AsyncSession = Depends(getdb)):
    query=select(Tournament).where(Tournament.status==status).order_by(Tournament.start_date).limit(limit)
    res=await db.execute(query)
    return res.scalars().all()

@router.get("/sponsors/filter")
async def getSponsors(min_budget:Decimal=Decimal("0"),limit:int=20,db: AsyncSession = Depends(getdb)):
    query=select(Sponsor,Tournament.tournament_name).join(
        Tournament, Sponsor.tournament_id==Tournament.tournament_id
    ).where(Sponsor.budget>=min_budget).order_by(Sponsor.budget.desc()).limit(limit)
    res=await db.execute(query)
    return [
        {
            "sponsor_id":sponsor.sponsor_id,
            "sponsor_name":sponsor.sponsor_name,
            "budget":sponsor.budget,
            "tournament_name":tournament_name
        }
        for sponsor, tournament_name in res.all()
    ]

@router.get("/analytics/organizerSponsors")
async def getOrganizerSponsors(db: AsyncSession = Depends(getdb)):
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
    rows=res.mappings().all()
    result=[]
    for r in rows:
        result.append(dict(r))
    return result



# commented = rewritten