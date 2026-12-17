from sqlalchemy.ext.asyncio import AsyncSession
from models.Sponsor import *
from repositories.orginizer import orginizerRepository
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, DataError
from schemas.tournament import OrginizerCreate
class OrginizerService:
    async def get_orginizers(self, db:AsyncSession):
        orgs=await orginizerRepository.get_all(db)
        if len(orgs)==0:
            raise HTTPException(status_code=404)
        return orgs
    async def get_orginizer_by_name(self, db:AsyncSession,orginizer_name:str):
        org=await orginizerRepository.get_by_name(db,orginizer_name)
        if org is None:
            raise HTTPException(status_code=404)
        return org
    async def get_last_org_activity(self, db:AsyncSession,orginizer_name:str):
        org=await orginizerRepository.get_last_activity(db,orginizer_name)
        if org is None:
            raise HTTPException(status_code=404)
        return org
    async def create_org(self, db:AsyncSession,data:OrginizerCreate):
        try:
            org=await orginizerRepository.new_orginizer(db,data)
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise HTTPException(status_code=409) from e
        return org