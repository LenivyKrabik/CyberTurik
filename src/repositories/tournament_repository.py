from datetime import datetime
from typing import Optional, Sequence
from sqlalchemy import select, func, delete, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.Tournament import Tournament, TournamentStatus
from models.Prize import Prize
from models.Sponsor import Sponsor
from models.Game import Game
from models.Orginizer import Orginizer
from models.TournamentParticipation import TournamentParticipation
from models.GameMatch import GameMatch, MatchStatus
from schemas.tournament import TournamentCreateRequest, TournamentAndOrginizerCreate


class TournamentRepository:

    @staticmethod
    async def create_with_prizes_and_sponsors(
        db: AsyncSession, data: TournamentCreateRequest
    ) -> Tournament:
        tournament = Tournament(
            game_id=data.game_id,
            orginizer_id=data.orginizer_id,
            tournament_name=data.tournament_name,
            start_date=data.start_date,
            status=data.status,
        )
        db.add(tournament)
        await db.flush()

        if data.prizes:
            prizes = [
                Prize(tournament_id=tournament.tournament_id, place=p.place, prize=p.prize)
                for p in data.prizes
            ]
            db.add_all(prizes)

        if data.sponsors:
            sponsors = [
                Sponsor(
                    tournament_id=tournament.tournament_id,
                    sponsor_name=s.sponsor_name,
                    budget=s.budget,
                )
                for s in data.sponsors
            ]
            db.add_all(sponsors)

        await db.flush()

        stmt = (
            select(Tournament)
            .options(selectinload(Tournament.prizes), selectinload(Tournament.sponsors))
            .where(Tournament.tournament_id == tournament.tournament_id)
        )
        res = await db.execute(stmt)
        return res.scalar_one()

 
    @staticmethod
    async def get_by_id_for_update(
        db: AsyncSession, tournament_id: int
    ) -> Optional[Tournament]:
        stmt = (
            select(Tournament)
            .where(Tournament.tournament_id == tournament_id)
            .with_for_update()
        )
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def count_participants(db: AsyncSession, tournament_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(TournamentParticipation)
            .where(TournamentParticipation.tournament_id == tournament_id)
        )
        res = await db.execute(stmt)
        return res.scalar_one()

    #їїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїїї
    @staticmethod
    async def count_finished_matches(db: AsyncSession, tournament_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(GameMatch)
            .where(
                GameMatch.tournament_id == tournament_id,
                GameMatch.status == MatchStatus.FINISHED,
            )
        )
        res = await db.execute(stmt)
        return res.scalar_one()

    @staticmethod
    async def hard_delete(db: AsyncSession, tournament_id: int) -> None:
        stmt = delete(Tournament).where(Tournament.tournament_id == tournament_id)
        await db.execute(stmt)

    @staticmethod
    async def search_tournaments(
        db: AsyncSession,
        query: Optional[str] = None,
        game_id: Optional[int] = None,
        status: Optional[TournamentStatus] = None,
        date_from: Optional[datetime] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> Sequence[dict]:
        stmt = (
            select(
                Tournament.tournament_id,
                Tournament.tournament_name,
                Tournament.start_date,
                Tournament.status,
                Game.game_id,
                Game.game_name,
                Orginizer.orginizer_name,
            )
            .join(Game, Tournament.game_id == Game.game_id)
            .join(Orginizer, Tournament.orginizer_id == Orginizer.orginizer_id)
        )

        if query:
            stmt = stmt.where(Tournament.tournament_name.ilike(f"%{query}%"))
        if game_id is not None:
            stmt = stmt.where(Tournament.game_id == game_id)
        if status is not None:
            stmt = stmt.where(Tournament.status == status)
        if date_from is not None:
            stmt = stmt.where(Tournament.start_date >= date_from)

        stmt = stmt.order_by(Tournament.start_date.asc()).limit(limit).offset(offset)
        res = await db.execute(stmt)
        return res.mappings().all()

    @staticmethod
    async def get_games_financial_analytics(db: AsyncSession) -> Sequence[dict]:
        sql = text("""
            WITH game_financials AS (
                SELECT 
                    g.game_id,
                    g.game_name,
                    g.game_genre::text AS game_genre,
                    COUNT(DISTINCT t.tournament_id) AS tournaments_count,
                    COUNT(DISTINCT tp.game_team_id) AS total_participating_teams,
                    COALESCE(SUM(s.budget), 0) AS total_sponsor_budget,
                    ROUND(COALESCE(AVG(s.budget), 0), 2) AS avg_sponsorship_size
                FROM game g
                JOIN tournament t ON g.game_id = t.game_id
                LEFT JOIN sponsor s ON t.tournament_id = s.tournament_id
                LEFT JOIN tournament_participation tp ON t.tournament_id = tp.tournament_id
                WHERE t.status IN ('happening', 'done')
                GROUP BY g.game_id, g.game_name, g.game_genre
                HAVING COUNT(DISTINCT t.tournament_id) >= 1
            )
            SELECT 
                game_id,
                game_name,
                game_genre,
                tournaments_count,
                total_participating_teams,
                total_sponsor_budget,
                avg_sponsorship_size,
                DENSE_RANK() OVER (ORDER BY total_sponsor_budget DESC) AS budget_rank,
                ROUND(
                    total_sponsor_budget * 100.0 / NULLIF(SUM(total_sponsor_budget) OVER (), 0), 
                    2
                ) AS market_share_percent
            FROM game_financials
            ORDER BY budget_rank ASC, total_participating_teams DESC;
        """)
        res = await db.execute(sql)
        return res.mappings().all()

    @staticmethod
    async def get_tournament_by_id(
        db: AsyncSession, tournament_id: int
    ) -> Tournament | None:
        query = select(Tournament).where(Tournament.tournament_id == tournament_id)
        res = await db.execute(query)
        return res.scalar_one_or_none()

    async def create_with_orginizer(db:AsyncSession,data:TournamentAndOrginizerCreate):
        new_org=Orginizer(
            orginizer_name=data.orginizer_name
        )
        db.add(new_org)
        await db.flush()
        new_t=Tournament(
            orginizer_id=new_org.orginizer_id,
            game_id=data.game_id,
            tournament_name=data.tournament_name,
            start_date=data.start_date,
            status=data.status
        )
        db.add(new_t)
        await db.flush()
        return new_org,new_t

    @staticmethod
    async def get_participating_game_team_ids(
        db: AsyncSession, tournament_id: int
    ) -> set[int]:
        stmt = select(TournamentParticipation.game_team_id).where(
            TournamentParticipation.tournament_id == tournament_id
        )
        res = await db.execute(stmt)
        return set(res.scalars().all())

    @staticmethod
    async def add_participations(
        db: AsyncSession, tournament_id: int, game_team_ids: list[int]
    ) -> None:
        participations = [
            TournamentParticipation(
                tournament_id=tournament_id,
                game_team_id=gt_id,
                place=None,
            )
            for gt_id in game_team_ids
        ]
        db.add_all(participations)
        await db.commit()

    @staticmethod
    async def get_participation(
        db: AsyncSession, tournament_id: int, game_team_id: int
    ) -> TournamentParticipation | None:
        stmt = select(TournamentParticipation).where(
            TournamentParticipation.tournament_id == tournament_id,
            TournamentParticipation.game_team_id == game_team_id,
        )
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def set_participation_place(
        db: AsyncSession, participation: TournamentParticipation, place: int
    ) -> None:
        participation.place = place
        await db.commit()
