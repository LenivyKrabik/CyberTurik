from datetime import date
from models import Player, CountryEnum, TeamPlayer, GameTeam, Team, Game, RoleEnum
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Sequence
from schemas.player import CreatePlayerIn


class PlayerRepository:
    @staticmethod
    async def search_players(db: AsyncSession, nickname: str | None, country: CountryEnum | None, limit: int, offset: int):
        query = (select(Player.player_id, Player.nickname)
        .order_by(Player.player_id)
        .limit(limit)
        .offset(offset))
        if nickname:
            query = query.where(Player.nickname.ilike(f"%{nickname}%"))
        if country is not None:
            query = query.where(Player.country == country)
        res = await db.execute(query)
        return res.mappings().all()

    @staticmethod
    async def get_player_info(db: AsyncSession, player_id: int):
        query = select(Player).where(Player.player_id == player_id)
        res = await db.execute(query)
        return res.scalar_one_or_none()

    @staticmethod
    async def get_player_by_nickname(db: AsyncSession, nickname: str):
        query = select(Player).where(Player.nickname == nickname)
        res = await db.execute(query)
        return res.scalar_one_or_none()

    @staticmethod
    async def create_player(db: AsyncSession, player_data: CreatePlayerIn):
        player = Player(
            nickname=player_data.nickname,
            first_name=player_data.first_name,
            last_name=player_data.last_name,
            date_of_birth=player_data.date_of_birth,
            country=player_data.country,
        )
        db.add(player)
        await db.commit()
        await db.refresh(player)
        return player

    @staticmethod
    async def get_active_memberships(db: AsyncSession, player_id: int):
        query = select(TeamPlayer).where(
            TeamPlayer.player_id == player_id,
            TeamPlayer.leave_date.is_(None),
        )
        res = await db.execute(query)
        return res.scalars().all()

    @staticmethod
    async def get_active_membership_in_game(db: AsyncSession, player_id: int, game_id: int):
        query = (
            select(TeamPlayer)
            .join(GameTeam, GameTeam.game_team_id == TeamPlayer.game_team_id)
            .where(
                TeamPlayer.player_id == player_id,
                TeamPlayer.leave_date.is_(None),
                GameTeam.game_id == game_id,
            )
        )
        res = await db.execute(query)
        return res.scalar_one_or_none()

    @staticmethod
    async def get_active_membership_in_game_team(db: AsyncSession, player_id: int, game_team_id: int):
        query = select(TeamPlayer).where(
            TeamPlayer.player_id == player_id,
            TeamPlayer.game_team_id == game_team_id,
            TeamPlayer.leave_date.is_(None),
        )
        res = await db.execute(query)
        return res.scalar_one_or_none()

    @staticmethod
    async def get_active_captain(db: AsyncSession, game_team_id: int):
        query = select(TeamPlayer).where(
            TeamPlayer.game_team_id == game_team_id,
            TeamPlayer.leave_date.is_(None),
            TeamPlayer.team_role == "Captain",
        )
        res = await db.execute(query)
        return res.scalar_one_or_none()

    @staticmethod
    async def add_team_player(
        db: AsyncSession,
        player_id: int,
        game_team_id: int,
        team_role: RoleEnum,
        join_date: date,
    ):
        tp = TeamPlayer(
            player_id=player_id,
            game_team_id=game_team_id,
            team_role=team_role,
            join_date=join_date,
        )
        db.add(tp)
        await db.commit()
        await db.refresh(tp)
        return tp

    @staticmethod
    async def delete_player(db: AsyncSession, player: Player):
        await db.delete(player)
        await db.commit()

    @staticmethod
    async def retire_memberships(db: AsyncSession, memberships: Sequence[TeamPlayer], leave_date: date):
        for m in memberships:
            m.leave_date = leave_date
        await db.commit()

    @staticmethod
    async def leave_membership(db: AsyncSession, tp: TeamPlayer, leave_date: date):
        tp.leave_date = leave_date
        await db.commit()