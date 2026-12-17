from sqlalchemy.ext.asyncio import AsyncSession
from models.Game import GameGenre
from repositories.games import GamesRepository
from schemas.games import CreateGameIn
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, DataError

class GamesService:
    async def search_games(self, db: AsyncSession, name: str | None = None, genre: GameGenre | None = None, limit: int = 20, offset: int = 0):
        if len(name) == 0:
            name = None
        answer = await GamesRepository.search_games(db, name, genre, limit, offset)
        if len(answer)==0:
            raise HTTPException(status_code=406, detail="Немає ігр які задовольняють критерії")
        return answer

    async def get_game_teams(self, db: AsyncSession, game_id: int, limit: int = 20, offset: int = 0):
        game_exists = await GamesRepository.game_id_exist(db, game_id)
        if game_exists is None:
            raise HTTPException(status_code=404, detail="Гра не існує")
        answer = await GamesRepository.get_game_teams(db, game_id, limit, offset)
        if len(answer)==0:
            raise HTTPException(status_code=406, detail="Завелкий offset")
        return answer

    async def create_game(self, db: AsyncSession, game_data: CreateGameIn):
        game_data.game_name = game_data.game_name.strip()
        check = await GamesRepository.game_name_exist(db, game_data.game_name)
        if check:
            raise HTTPException(status_code=409, detail="Гра вже існує")
        game = await GamesRepository.create_game(db, game_data)
        return game

    async def get_game_info(self, db: AsyncSession, game_id: int):
        game = await GamesRepository.game_id_exist(db, game_id)
        if game is None:
            raise HTTPException(status_code=404, detail="Гри не існує")
        return game
            
    async def rank_games_activity(self, db: AsyncSession):
        result = await GamesRepository.rank_games_activity(db)
        if len(result)==0:
            raise HTTPException(status_code=404, detail="За останній рік не було турнірів")
        return result