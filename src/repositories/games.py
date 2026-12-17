from models.Game import GameGenre, Game
from models.GameTeam import GameTeam
from models.Team import Team
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from array import array
from schemas.games import CreateGameIn


class GamesRepository:
    @staticmethod
    async def search_games(db: AsyncSession, name: str | None, genre: GameGenre | None, limit: int | None, offset: int | None)-> array.array[Game]:
        querry = select(Game).limit(limit).order_by(Game.game_name.asc())
        if name:
            querry = querry.where(Game.game_name.ilike(f"%{name}%"))
        if genre:
            querry = querry.where(Game.game_genre == genre)
        if offset:
            querry = querry.offset(offset)
        res = await db.execute(querry)
        return res.scalars().all()

    @staticmethod
    async def get_game_teams(db: AsyncSession, game_id: int, limit: int, offset: int):
        querry = (
            select(Team.team_id, Team.team_name, Team.country)
            .select_from(Game)
            .join(GameTeam, Game.game_id == GameTeam.game_id)
            .join(Team, Team.team_id == GameTeam.team_id)
            .where(Game.game_id == game_id)
            .limit(limit)
            .offset(offset)
            )
        res = await db.execute(querry)
        return res.mappings().all()
        
    @staticmethod
    async def create_game(db: AsyncSession, game_data: CreateGameIn):
        game = Game(
            game_name = game_data.game_name,
            game_genre = game_data.game_genre
        )

        db.add(game)
        await db.commit()
        await db.refresh(game)

        return game

    @staticmethod
    async def game_id_exist(db: AsyncSession, id: int):
        request = select(Game).where(Game.game_id == id)
        answer = await db.execute(request)
        return answer.scalar_one_or_none()

    @staticmethod
    async def game_name_exist(db: AsyncSession, name: str):
        request = select(Game).where(Game.game_name == name)
        answer = await db.execute(request)
        return answer.scalar_one_or_none()

    @staticmethod
    async def rank_games_activity(db: AsyncSession):
        request = text('''
                SELECT
                    DENSE_RANK() OVER (ORDER BY COUNT(gm.game_match_id) desc) as rank,
                    g.game_name,
                    COUNT(gm.game_match_id) as match_count
                FROM game g
                JOIN tournament t USING (game_id)
                JOIN game_match gm USING (tournament_id)
                WHERE t.status <> 'cancelled'
                    AND gm.status <> 'cancelled'
                    AND CURRENT_DATE <= t.start_date + INTERVAL '1 year'
                GROUP BY g.game_name, g.game_id
                ORDER BY rank asc, game_name asc;
                ''')
        res = await db.execute(request)
        return res.mappings().all()