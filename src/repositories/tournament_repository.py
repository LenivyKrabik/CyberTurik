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
    def __init__(self, db: AsyncSession):
        self.db = db

    # 1. CREATE
    async def create_with_prizes_and_sponsors(
        self, data: TournamentCreateRequest
    ) -> Tournament:
        tournament = Tournament(
            game_id=data.game_id,
            orginizer_id=data.orginizer_id,
            tournament_name=data.tournament_name,
            start_date=data.start_date,
            status=data.status,
        )
        self.db.add(tournament)
        await self.db.flush()

        if data.prizes:
            prizes = [
                Prize(tournament_id=tournament.tournament_id, place=p.place, prize=p.prize)
                for p in data.prizes
            ]
            self.db.add_all(prizes)

        if data.sponsors:
            sponsors = [
                Sponsor(
                    tournament_id=tournament.tournament_id,
                    sponsor_name=s.sponsor_name,
                    budget=s.budget,
                )
                for s in data.sponsors
            ]
            self.db.add_all(sponsors)

        await self.db.flush()

        stmt = (
            select(Tournament)
            .options(selectinload(Tournament.prizes), selectinload(Tournament.sponsors))
            .where(Tournament.tournament_id == tournament.tournament_id)
        )
        res = await self.db.execute(stmt)
        return res.scalar_one()

    # 2. UPDATE (FOR UPDATE lock)
    async def get_by_id_for_update(self, tournament_id: int) -> Optional[Tournament]:
        stmt = (
            select(Tournament)
            .where(Tournament.tournament_id == tournament_id)
            .with_for_update()
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def count_participants(self, tournament_id: int) -> int:
        stmt = select(func.count()).select_from(TournamentParticipation).where(
            TournamentParticipation.tournament_id == tournament_id
        )
        res = await self.db.execute(stmt)
        return res.scalar_one()

    # 3. DELETE
    async def count_finished_matches(self, tournament_id: int) -> int:
        stmt = select(func.count()).select_from(GameMatch).where(
            GameMatch.tournament_id == tournament_id,
            GameMatch.status == MatchStatus.FINISHED,
        )
        res = await self.db.execute(stmt)
        return res.scalar_one()

    async def hard_delete(self, tournament_id: int) -> None:
        stmt = delete(Tournament).where(Tournament.tournament_id == tournament_id)
        await self.db.execute(stmt)

    # 4. УНІВЕРСАЛЬНИЙ ПОШУК ТА ФІЛЬТРАЦІЯ (за назвою, грою, статусом, датою)
    async def search_tournaments(
        self,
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
        res = await self.db.execute(stmt)
        return res.mappings().all()

    # 5. ANALYTICAL SELECT
    async def get_games_financial_analytics(self) -> Sequence[dict]:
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
        res = await self.db.execute(sql)
        return res.mappings().all()

    async def create_with_orginizer(db:AsyncSession,data:TournamentAndOrginizerCreate):
        new_org=Orginizer(
            orginizer_name:data.orginizer_name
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
