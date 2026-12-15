from models import Player, CountryEnum
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

class PlayerRepository:
    @staticmethod
    async def get_player_info(db:AsyncSession, player_id):
        query = select(Player).where(Player.player_id == player_id)
        res = await db.execute(query)
        return res.scalar_one_or_none()