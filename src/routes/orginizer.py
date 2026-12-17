from fastapi import APIRouter, Depends, Header, Path
from sqlalchemy.ext.asyncio import AsyncSession
from dbService import getdb
from sqlalchemy import select
from models import Orginizer
from schemas.tournament import OrginizerCreate
from services.orginizer_service import OrginizerService
from typing import Annotated
from uuid import UUID
from services.rights_checker import check_admin_rights
from pydantic import Field
orgServ=OrginizerService()
router=APIRouter(prefix="/orginizers",tags=["Orginizer"])
@router.get("/")
async def orginizersGet(db:AsyncSession=Depends(getdb)):
    return await orgServ.get_orginizers(db)
@router.get("/{orginizer_name}")
async def orginizerGetByName(
    orginizer_name:str=Path(...,min_length=1,max_length=34),
    db:AsyncSession=Depends(getdb)
):
    return await orgServ.get_orginizer_by_name(db,orginizer_name)
@router.get("/{orginizer_name}/last_active")
async def orginizerGetLastActivity(
    orginizer_name:str=Path(...,min_length=1,max_length=34),
    db:AsyncSession=Depends(getdb)
):
    return await orgServ.get_last_org_activity(db,orginizer_name)
@router.post("/")
async def orginizerNew(
    data:OrginizerCreate,
    x_api_key: Annotated[UUID | None, Header()] = None,
    db:AsyncSession=Depends(getdb)
):
    await check_admin_rights(db,x_api_key)
    return await orgServ.create_org(db,data)