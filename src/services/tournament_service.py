from datetime import datetime, timezone
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models.Tournament import TournamentStatus
from repositories.teams import TeamsRepository
from repositories.tournament_repository import TournamentRepository
from schemas.tournament import *


class TournamentService:
    async def create_tournament(
        self, db: AsyncSession, data: TournamentCreateRequest
    ):
        if data.start_date <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Дата початку турніру має бути в майбутньому",
            )
        try:
            data.tournament_name = data.tournament_name.strip()
            tournament = await TournamentRepository.create_with_prizes_and_sponsors(
                db, data
            )
            await db.commit()
            return tournament
        except IntegrityError as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Невірний game_id або orginizer_id",
            ) from e

    async def start_tournament(self, db: AsyncSession, tournament_id: int):
        tournament = await TournamentRepository.get_by_id_for_update(
            db, tournament_id
        )
        if not tournament:
            raise HTTPException(status_code=404, detail="Турнір не знайдено")

        if tournament.status not in (
            TournamentStatus.PLANNED,
            TournamentStatus.IN_WORKS,
        ):
            raise HTTPException(
                status_code=409,
                detail=f"Неможливо запустити турнір зі статусом '{tournament.status.value}'",
            )

        if await TournamentRepository.count_participants(db, tournament_id) < 2:
            raise HTTPException(
                status_code=400,
                detail="Для старту потрібно мінімум 2 зареєстровані команди",
            )

        tournament.status = TournamentStatus.HAPPENING
        await db.commit()

        return {
            "tournament_id": tournament.tournament_id,
            "status": tournament.status,
        }

    async def delete_cancelled_tournament(
        self, db: AsyncSession, tournament_id: int
    ):
        tournament = await TournamentRepository.get_by_id_for_update(
            db, tournament_id
        )
        if not tournament:
            raise HTTPException(status_code=404, detail="Турнір не знайдено")

        if tournament.status != TournamentStatus.CANCELLED:
            raise HTTPException(
                status_code=409,
                detail="Видаляти можна лише скасовані турніри (cancelled)",
            )

        if await TournamentRepository.count_finished_matches(db, tournament_id) > 0:
            raise HTTPException(
                status_code=409,
                detail="Неможливо видалити турнір із завершеними матчами",
            )

        await TournamentRepository.hard_delete(db, tournament_id)
        await db.commit()

        return {"deleted_tournament_id": tournament_id}

    async def search_tournaments(
        self,
        db: AsyncSession,
        query: Optional[str],
        game_id: Optional[int],
        tournament_status: Optional[TournamentStatus],
        date_from: Optional[datetime],
        limit: int,
        offset: int,
    ):
        return await TournamentRepository.search_tournaments(
            db, query, game_id, tournament_status, date_from, limit, offset
        )

    async def get_financial_analytics(self, db: AsyncSession):
        return await TournamentRepository.get_games_financial_analytics(db)

    async def create_with_orginizer(self,db:AsyncSession, data:TournamentAndOrginizerCreate):
        try:
            org,tour=await TournamentRepository.create_with_orginizer(db,data)
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise HTTPException(status_code=409) from e
        return org,tour

    async def sign_up_teams(
        self, db: AsyncSession, tournament_id: int, data: SignUpTeamsIn
    ) -> None:
        if len(data.teams_id) == 0:
            raise HTTPException(status_code=422, detail="Список команд не може бути порожнім")

        tournament = await TournamentRepository.get_tournament_by_id(db, tournament_id)
        if tournament is None:
            raise HTTPException(status_code=404, detail="Турнір не знайдено")

        unique_team_ids = list(dict.fromkeys(data.teams_id))
        game_team_ids: list[int] = []
        for team_id in unique_team_ids:
            team_check = await TeamsRepository.get_team_info(db, team_id)
            if len(team_check) == 0:
                raise HTTPException(status_code=404, detail=f"Команди {team_id} не існує")

            gt = await TeamsRepository.check_game_team_exist(
                db, team_id, tournament.game_id
            )
            if gt is None:
                raise HTTPException(
                    status_code=409,
                    detail=f"Команда {team_id} не приймає участь в грі",
                )
            game_team_ids.append(gt.game_team_id)

        existing_gt_ids = await TournamentRepository.get_participating_game_team_ids(
            db, tournament_id
        )
        new_gt_ids = [gt_id for gt_id in game_team_ids if gt_id not in existing_gt_ids]
        if new_gt_ids:
            await TournamentRepository.add_participations(db, tournament_id, new_gt_ids)

    async def set_place(
        self, db: AsyncSession, tournament_id: int, data: SetPlaceIn
    ) -> None:
        if data.place <= 0:
            raise HTTPException(status_code=422, detail="Місце має бути більше нуля")

        tournament = await TournamentRepository.get_tournament_by_id(db, tournament_id)
        if tournament is None:
            raise HTTPException(status_code=404, detail="Турнір не знайдено")

        team_check = await TeamsRepository.get_team_info(db, data.team_id)
        if len(team_check) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")

        gt = await TeamsRepository.check_game_team_exist(
            db, data.team_id, tournament.game_id
        )
        if gt is None:
            raise HTTPException(
                status_code=409, detail="Команда не приймає участь у цьому турнірі"
            )

        participation = await TournamentRepository.get_participation(
            db, tournament_id, gt.game_team_id
        )
        if participation is None:
            raise HTTPException(
                status_code=409, detail="Команда не приймає участь у цьому турнірі"
            )

        await TournamentRepository.set_participation_place(db, participation, data.place)