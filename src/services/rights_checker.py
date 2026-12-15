from sqlalchemy.ext.asyncio import AsyncSession
from repositories.api_keys import APIKeyRepository
from fastapi import HTTPException
from models.ApiKey import APIRights

# This could be class with lots methods, but for now there is only two roles: no rights and admin so no need for more than one rights checker function

async def check_admin_rights(db: AsyncSession, api_key: str):
    if api_key is None:
        raise HTTPException(status_code=403)
    rights = await APIKeyRepository.get_rights(db, api_key)
    if rights is None:
        raise HTTPException(status_code=403)
    assert isinstance(rights, APIRights)

    if rights.value != "admin":
        raise HTTPException(status_code=403)
    
    
