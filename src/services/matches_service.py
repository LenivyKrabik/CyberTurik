from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from models.GameMatch import MatchStatus
from repositories.matches import MatchesRepository
from repositories.teams import TeamsRepository
from repositories.tournament_repository import TournamentRepository
from schemas.matches import CreateMatchIn, CreateMatchOut, MatchOut, SetMatchWinnerIn


class MatchesService:
    @staticmethod
    def _build_match_out(rows) -> MatchOut:
        match = rows[0].GameMatch
        team1_id = rows[0].GameTeam.team_id
        team2_id = rows[1].GameTeam.team_id
        winner_id = None
        for row in rows:
            if row.MatchParticipant.is_winner is True:
                winner_id = row.GameTeam.team_id
                break

        return MatchOut(
            match_id=match.game_match_id,
            tournament_id=match.tournament_id,
            team1_id=team1_id,
            team2_id=team2_id,
            status=match.status,
            winner_id=winner_id,
        )

    async def get_match(self, db: AsyncSession, match_id: int) -> MatchOut:
        rows = await MatchesRepository.get_match_with_participants(db, match_id)
        if len(rows) < 2:
            raise HTTPException(status_code=404, detail="Матчу не існує")
        return self._build_match_out(rows)

    async def create_match(self, db: AsyncSession, match_data: CreateMatchIn) -> CreateMatchOut:
        tournament = await TournamentRepository.get_tournament_by_id(db, match_data.tournament_id)
        if tournament is None:
            raise HTTPException(status_code=404, detail="Турніру не існує")

        team1_check = await TeamsRepository.get_team_info(db, match_data.team1_id)
        if len(team1_check) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")

        team2_check = await TeamsRepository.get_team_info(db, match_data.team2_id)
        if len(team2_check) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")

        if match_data.team1_id == match_data.team2_id:
            raise HTTPException(status_code=422, detail="Команда не може грати сама з собою")

        match_date = (
            match_data.match_date
            if match_data.match_date.tzinfo is not None
            else match_data.match_date.replace(tzinfo=timezone.utc)
        )
        if match_date <= datetime.now(timezone.utc):
            raise HTTPException(status_code=422, detail="Дата проведення в минулому")

        gt1 = await TeamsRepository.check_game_team_exist(
            db, match_data.team1_id, tournament.game_id
        )
        gt2 = await TeamsRepository.check_game_team_exist(
            db, match_data.team2_id, tournament.game_id
        )
        if gt1 is None or gt2 is None:
            raise HTTPException(status_code=409, detail="Команда не приймає участь в грі")

        match = await MatchesRepository.create_match(
            db,
            match_data.tournament_id,
            gt1.game_team_id,
            gt2.game_team_id,
            match_date,
        )

        return CreateMatchOut(
            match_id=match.game_match_id,
            tournament_id=match.tournament_id,
            team1_id=match_data.team1_id,
            team2_id=match_data.team2_id,
            match_date=match.match_date,
        )

    async def start_match(self, db: AsyncSession, match_id: int) -> CreateMatchOut:
        rows = await MatchesRepository.get_match_with_participants(db, match_id)
        if len(rows) < 2:
            raise HTTPException(status_code=404, detail="Матчу не існує")

        match = rows[0].GameMatch
        if match.status != MatchStatus.PLANNED:
            raise HTTPException(status_code=409, detail="Матч вже почався")

        started_at = datetime.now(timezone.utc)
        match = await MatchesRepository.start_match(db, match, started_at)

        return CreateMatchOut(
            match_id=match.game_match_id,
            tournament_id=match.tournament_id,
            team1_id=rows[0].GameTeam.team_id,
            team2_id=rows[1].GameTeam.team_id,
            match_date=match.match_date,
        )

    async def set_match_winner(
        self, db: AsyncSession, match_id: int, winner_data: SetMatchWinnerIn
    ) -> MatchOut:
        rows = await MatchesRepository.get_match_with_participants(db, match_id)
        if len(rows) < 2:
            raise HTTPException(status_code=404, detail="Матчу не існує")

        match = rows[0].GameMatch
        if match.status == MatchStatus.CANCELLED:
            raise HTTPException(status_code=409, detail="Матч скасовано")

        winner_gt_id = None
        participants = []
        for row in rows:
            participants.append(row.MatchParticipant)
            if row.GameTeam.team_id == winner_data.team_id:
                winner_gt_id = row.GameTeam.game_team_id

        if winner_gt_id is None:
            raise HTTPException(status_code=404, detail="Команда не приймає участь у цьому матчі")

        await MatchesRepository.set_match_winner(db, match, participants, winner_gt_id)
        updated_rows = await MatchesRepository.get_match_with_participants(db, match_id)
        return self._build_match_out(updated_rows)

    async def cancel_match(self, db: AsyncSession, match_id: int) -> MatchOut:
        rows = await MatchesRepository.get_match_with_participants(db, match_id)
        if len(rows) < 2:
            raise HTTPException(status_code=404, detail="Матчу не існує")

        match = rows[0].GameMatch
        if match.status == MatchStatus.CANCELLED:
            raise HTTPException(status_code=409, detail="Матч вже відмінено")
        if match.status == MatchStatus.FINISHED:
            raise HTTPException(status_code=409, detail="Матч вже завершено")

        await MatchesRepository.cancel_match(db, match)
        updated_rows = await MatchesRepository.get_match_with_participants(db, match_id)
        return self._build_match_out(updated_rows)

