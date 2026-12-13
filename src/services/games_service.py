from sqlalchemy.ext.asyncio import AsyncSession
from models.Game import GameGenre
from repositories.games import GamesRepository
from schemas.games import CreateGameIn

class GamesService:
    async def search_games(self, db: AsyncSession, name: str | None = None, genre: GameGenre | None = None, limit: int = 20, offset: int = 0):
        if len(name) == 0:
            name = None
        answer = await GamesRepository.search_games(db, name, genre, limit, offset)
        return answer

    async def get_game_teams(self, db: AsyncSession, game_name: str, limit: int = 20, offset: int = 0):
        answer = await GamesRepository.get_game_teams(db, game_name, limit, offset)
        return answer

    async def create_game(self, db: AsyncSession, game_data: CreateGameIn):
        game = await GamesRepository.create_game(db, game_data)
        new_cache = self.cached_games.copy()
        new_cache.append(game.game_name)
        self.cached_games = new_cache
        return game
            
        