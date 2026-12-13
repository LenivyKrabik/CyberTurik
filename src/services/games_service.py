from sqlalchemy.ext.asyncio import AsyncSession
from models.Game import GameGenre
from repositories.games import GamesRepository
from fastapi import HTTPException
from schemas.games import CreateGameIn

class GamesService:
    cached_games = [] # No lock in exchange for only assigning new values to cache. NEVER UPDATE THIS ARRAY. ASSIGN TO CHANGED COPY

    def __init__(self, games):
        self.cached_games = games

    @staticmethod
    async def create(db: AsyncSession):
        games = await GamesRepository.search_games(db, None, None, None, None)
        cache = []
        for game in games:
            cache.append(game.game_name)
        return GamesService(cache)

    async def search_games(self, db: AsyncSession, name: str | None = None, genre: GameGenre | None = None, limit: int = 20, offset: int = 0):
        if len(name) == 0:
            name = None
        answer = await GamesRepository.search_games(db, name, genre, limit, offset)
        return answer

    async def get_game_teams(self, db: AsyncSession, game_name: str, limit: int = 20, offset: int = 0):
        if game_name in GamesService.cached_games:
            raise HTTPException(status_code=404, detail="Гри не існує")
        answer = await GamesRepository.get_game_teams(db, game_name, limit, offset)
        return answer

    async def create_game(self, db: AsyncSession, game_data: CreateGameIn):
        if game_data.game_name in self.cached_games:
            raise HTTPException(status_code=409, detail="Гра вже існує")
        game = await GamesRepository.create_game(db, game_data)
        new_cache = self.cached_games.copy()
        new_cache.append(game.game_name)
        self.cached_games = new_cache
        return game
            
        