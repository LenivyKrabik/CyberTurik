from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.ApiKey import ApiKey

class APIKeyRepository:
    @staticmethod
    async def get_rights(db: AsyncSession, api_key: str):
        request = select(ApiKey).where(ApiKey.api_key == api_key)
        answer = await db.execute(request)
        rights = answer.scalar_one_or_none()
        if rights:
            return rights.rights
        else:
            return None
