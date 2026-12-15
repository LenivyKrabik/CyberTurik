from models.Team import Team
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.Base import CountryEnum
from models.GameTeam import GameTeam
from models.Game import Game
from models.TeamPlayer import TeamPlayer
from models.Player import Player
from schemas.teams import CreateTeamIn, NewTeamGameIn


class TeamsRepository:
    @staticmethod
    async def serach_teams(db: AsyncSession, name: str | None, country: CountryEnum | None, limit: int | None, offset: int | None):
        query = select(Team).limit(limit)
        if name:
            query = query.where(Team.team_name.ilike(f"%{name}%"))
        if country:
            query = query.where(Team.country == country)
        if offset:
            query = query.offset(offset)
        res = await db.execute(query)
        return res.scalars().all()

    @staticmethod
    async def get_team_info(db: AsyncSession, team_id: int):
        query = (
            select(Team, Game, GameTeam)
            .where(Team.team_id == team_id)
            .join(GameTeam, GameTeam.team_id == Team.team_id, isouter=True)
            .join(Game, Game.game_id == GameTeam.game_id, isouter=True)
            )
        res = await db.execute(query)
        return res.mappings().all()

    @staticmethod
    async def get_game_team_info(db: AsyncSession, team_id: int, game_id: int):
        query = (
            select(GameTeam, Team, Game, TeamPlayer, Player)
            .join(Team, Team.team_id == GameTeam.team_id)
            .join(Game, Game.game_id == GameTeam.game_id)
            .join(TeamPlayer, TeamPlayer.game_team_id == GameTeam.game_team_id)
            .join(Player, Player.player_id == TeamPlayer.player_id)
            .where(GameTeam.game_id == game_id,
                   GameTeam.team_id == team_id,
                   TeamPlayer.leave_date.is_(None)
                   )
        )
        res = await db.execute(query)
        return res.mappings().all()

    @staticmethod
    async def create_team(db: AsyncSession, team_data:CreateTeamIn):
        team = Team(
            team_name = team_data.team_name,
            country = team_data.team_country
        )
        db.add(team)
        await db.commit()
        await db.refresh(team)

        return team

    @staticmethod
    async def check_team_exist(db:AsyncSession, team_name: str):
        query = select(Team).where(Team.team_name == team_name)
        res = await db.execute(query)
        return res.scalar_one_or_none()

    @staticmethod
    async def create_game_team(db:AsyncSession, team_id: int, game_team_data: NewTeamGameIn):
        gt = GameTeam(
            game_id = game_team_data.game_id,
            team_id = team_id
        ) 
        db.add(gt)
        await db.flush()
        await db.refresh(gt)

        players = []
        for guy in game_team_data.players:
            player = TeamPlayer(
                player_id = guy.player_id,
                game_team_id = gt.game_team_id,
                team_role = guy.role,
                join_date = guy.join_date,
                leave_date = None
            )
            db.add(player)
            players.append(player)
        await db.commit()
        for guy in players:
            await db.refresh(guy)
        return {
            "GameTeam" : gt,
            "players" : players
            }

    @staticmethod
    async def check_game_team_exist(db:AsyncSession, team_id: int, game_id: int):
        query = select(GameTeam).where(GameTeam.team_id == team_id, GameTeam.game_id == game_id)
        res = await db.execute(query)
        return res.scalar_one_or_none()