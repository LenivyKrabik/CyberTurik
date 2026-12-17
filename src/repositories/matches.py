from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.GameMatch import GameMatch, MatchStatus
from models.GameTeam import GameTeam
from models.MatchParticipant import MatchParticipant
from models.Tournament import Tournament


class MatchesRepository:
    @staticmethod
    async def get_match_with_participants(db: AsyncSession, match_id: int):
        query = (
            select(GameMatch, MatchParticipant, GameTeam)
            .join(MatchParticipant, GameMatch.game_match_id == MatchParticipant.game_match_id)
            .join(GameTeam, MatchParticipant.game_team_id == GameTeam.game_team_id)
            .where(GameMatch.game_match_id == match_id)
            .order_by(MatchParticipant.game_team_id.asc())
        )
        res = await db.execute(query)
        return res.all()

    @staticmethod
    async def create_match(
        db: AsyncSession,
        tournament_id: int,
        game_team1_id: int,
        game_team2_id: int,
        match_date: datetime,
    ) -> GameMatch:
        match = GameMatch(
            tournament_id=tournament_id,
            status=MatchStatus.PLANNED,
            match_date=match_date,
        )
        db.add(match)
        await db.flush()

        p1 = MatchParticipant(game_match_id=match.game_match_id, game_team_id=game_team1_id)
        p2 = MatchParticipant(game_match_id=match.game_match_id, game_team_id=game_team2_id)
        db.add(p1)
        db.add(p2)

        await db.commit()
        await db.refresh(match)
        return match

    @staticmethod
    async def start_match(
        db: AsyncSession,
        match: GameMatch,
        started_at: datetime,
    ) -> GameMatch:
        match.status = MatchStatus.IN_PROGRESS
        match.match_date = started_at
        await db.commit()
        await db.refresh(match)
        return match

    @staticmethod
    async def set_match_winner(
        db: AsyncSession,
        match: GameMatch,
        participants: list[MatchParticipant],
        winner_game_team_id: int,
    ) -> GameMatch:
        match.status = MatchStatus.FINISHED
        for participant in participants:
            participant.is_winner = participant.game_team_id == winner_game_team_id
        await db.commit()
        await db.refresh(match)
        return match

    @staticmethod
    async def cancel_match(db: AsyncSession, match: GameMatch) -> GameMatch:
        match.status = MatchStatus.CANCELLED
        await db.commit()
        await db.refresh(match)
        return match

    @staticmethod
    async def cancel_match(db: AsyncSession, match: GameMatch) -> GameMatch:
        match.status = MatchStatus.CANCELLED
        await db.commit()
        await db.refresh(match)
        return match

