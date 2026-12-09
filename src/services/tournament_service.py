from datetime import datetime, timezone
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models.Tournament import TournamentStatus
from repositories.tournament_repository import TournamentRepository
from schemas.tournament import TournamentCreateRequest


class TournamentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = TournamentRepository(db)

    async def create_tournament(self, data: TournamentCreateRequest):
        if data.start_date <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Дата початку турніру має бути в майбутньому",
            )
        try:
            async with self.db.begin():
                return await self.repo.create_with_prizes_and_sponsors(data)
        except IntegrityError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Невірний game_id або orginizer_id",
            ) from e

    async def start_tournament(self, tournament_id: int):
        async with self.db.begin():
            tournament = await self.repo.get_by_id_for_update(tournament_id)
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

            if await self.repo.count_participants(tournament_id) < 2:
                raise HTTPException(
                    status_code=400,
                    detail="Для старту потрібно мінімум 2 зареєстровані команди",
                )

            if await self.repo.count_prizes(tournament_id) < 1:
                raise HTTPException(
                    status_code=400,
                    detail="У турніру має бути хоча б один приз",
                )

            tournament.status = TournamentStatus.HAPPENING

        return {
            "tournament_id": tournament.tournament_id,
            "status": tournament.status,
        }

    async def delete_cancelled_tournament(self, tournament_id: int):
        async with self.db.begin():
            tournament = await self.repo.get_by_id_for_update(tournament_id)
            if not tournament:
                raise HTTPException(status_code=404, detail="Турнір не знайдено")

            if tournament.status != TournamentStatus.CANCELLED:
                raise HTTPException(
                    status_code=409,
                    detail="Видаляти можна лише скасовані турніри (cancelled)",
                )

            if await self.repo.count_finished_matches(tournament_id) > 0:
                raise HTTPException(
                    status_code=409,
                    detail="Неможливо видалити турнір із завершеними матчами",
                )

            await self.repo.hard_delete(tournament_id)

        return {"deleted_tournament_id": tournament_id}

    async def list_by_game(
        self, game_name: str, tournament_status: TournamentStatus, limit: int, offset: int
    ):
        return await self.repo.get_by_game_name_and_status(
            game_name, tournament_status, limit, offset
        )

    async def search_tournaments(
        self, query: Optional[str], date_from: Optional[datetime], limit: int, offset: int
    ):
        return await self.repo.search_tournaments(query, date_from, limit, offset)

    async def get_financial_analytics(self):
        return await self.repo.get_games_financial_analytics()
