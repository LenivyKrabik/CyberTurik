from datetime import date
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from models.Base import CountryEnum
from repositories.games import GamesRepository
from repositories.player import PlayerRepository
from repositories.teams import TeamsRepository
from schemas.player import (
    ChangeTeamIn,
    CreatePlayerIn,
    JoinTeamIn,
    PlayerTeamActionIn,
)


class PlayerService:
    async def _check_team_and_game(self, db: AsyncSession, team_id: int, game_id: int):
        team = await TeamsRepository.get_team_info(db, team_id)
        if len(team) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")
        game = await GamesRepository.game_id_exist(db, game_id)
        if game is None:
            raise HTTPException(status_code=404, detail="Гри не існує")
        gt = await TeamsRepository.check_game_team_exist(db, team_id, game_id)
        if gt is None:
            raise HTTPException(status_code=404, detail="Команда не бере участі в цій грі")
        return gt

    async def search_players(
        self,
        db: AsyncSession,
        nickname: str | None = None,
        country: CountryEnum | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        res = await PlayerRepository.search_players(db, nickname, country, limit, offset)
        if len(res) == 0:
            raise HTTPException(status_code=406, detail="Гравців не знайдено")
        else: 
            return res

    async def get_player_info(self, db: AsyncSession, player_id: int):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")
        return player

    async def create_player(self, db: AsyncSession, player_data: CreatePlayerIn):
        player_data.nickname = player_data.nickname.strip()
        player_data.first_name = player_data.first_name.strip()
        player_data.last_name = player_data.last_name.strip()
        if len(player_data.nickname) == 0 or len(player_data.first_name) == 0 or len(player_data.last_name) == 0:
            raise HTTPException(status_code=422, detail="Поля не можуть бути порожніми")

        existing = await PlayerRepository.get_player_by_nickname(db, player_data.nickname)
        if existing:
            raise HTTPException(status_code=409, detail="Нік вже зайнятий")

        return await PlayerRepository.create_player(db, player_data)

    async def retire_player(self, db: AsyncSession, player_id: int):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        memberships = await PlayerRepository.get_active_memberships(db, player_id)
        if len(memberships) == 0:
            raise HTTPException(status_code=409, detail="Гравець не перебуває в жодній команді")

        await PlayerRepository.retire_memberships(db, memberships, date.today())

        return {
            "player_id": player.player_id,
            "nickname": player.nickname,
        }

    async def join_team(self, db: AsyncSession, player_id: int, data: JoinTeamIn):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        gt = await self._check_team_and_game(db, data.team_id, data.game_id)

        existing_in_game = await PlayerRepository.get_active_membership_in_game(db, player_id, data.game_id)
        if existing_in_game:
            raise HTTPException(status_code=409, detail="Гравець вже перебуває в команді для цієї гри")

        if data.team_role == "Captain":
            cap = await PlayerRepository.get_active_captain(db, gt.game_team_id)
            if cap:
                raise HTTPException(status_code=409, detail="У команді вже є капітан")

        join_dt = data.join_date or date.today()
        await PlayerRepository.add_team_player(db, player_id, gt.game_team_id, data.team_role, join_dt)
        names = await TeamsRepository.get_team_and_game_names(db, data.team_id, data.game_id)

        return {
            "player_id": player.player_id,
            "nickname": player.nickname,
            "team_id": data.team_id,
            "team_name": names.team_name,
            "game_id": data.game_id,
            "game_name": names.game_name,
        }

    async def leave_team(self, db: AsyncSession, player_id: int, data: PlayerTeamActionIn):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        gt = await self._check_team_and_game(db, data.team_id, data.game_id)

        tp = await PlayerRepository.get_active_membership_in_game_team(db, player_id, gt.game_team_id)
        if tp is None:
            raise HTTPException(status_code=409, detail="Гравець не в команді")

        await PlayerRepository.leave_membership(db, tp, date.today())
        names = await TeamsRepository.get_team_and_game_names(db, data.team_id, data.game_id)

        return {
            "player_id": player.player_id,
            "nickname": player.nickname,
            "team_id": data.team_id,
            "team_name": names.team_name,
            "game_id": data.game_id,
            "game_name": names.game_name,
        }

    async def change_team(self, db: AsyncSession, player_id: int, data: ChangeTeamIn):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        new_gt = await self._check_team_and_game(db, data.new_team_id, data.game_id)

        old_tp = await PlayerRepository.get_active_membership_in_game(db, player_id, data.game_id)

        if old_tp and old_tp.game_team_id == new_gt.game_team_id:
            raise HTTPException(status_code=409, detail="Гравець вже перебуває в цій команді")

        new_role = data.role or "Player"
        if new_role == "Captain":
            cap = await PlayerRepository.get_active_captain(db, new_gt.game_team_id)
            if cap:
                raise HTTPException(status_code=409, detail="У команді вже є капітан")

        if old_tp:
            old_tp.leave_date = date.today()
        await PlayerRepository.add_team_player(db, player_id, new_gt.game_team_id, new_role, date.today())
        names = await TeamsRepository.get_team_and_game_names(db, data.new_team_id, data.game_id)

        return {
            "player_id": player.player_id,
            "nickname": player.nickname,
            "role": new_role,
            "team_id": data.new_team_id,
            "team_name": names.team_name,
            "game_id": data.game_id,
            "game_name": names.game_name,
        }

    async def promote_player(self, db: AsyncSession, player_id: int, data: PlayerTeamActionIn):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        gt = await self._check_team_and_game(db, data.team_id, data.game_id)

        tp = await PlayerRepository.get_active_membership_in_game_team(db, player_id, gt.game_team_id)
        if tp is None:
            raise HTTPException(status_code=409, detail="Гравець не в команді")

        if tp.team_role == "Captain":
            raise HTTPException(status_code=409, detail="Гравець вже є капітаном")

        old_cap = await PlayerRepository.get_active_captain(db, gt.game_team_id)
        await TeamsRepository.pass_capitan(db, old_cap, tp)
        names = await TeamsRepository.get_team_and_game_names(db, data.team_id, data.game_id)

        return {
            "player_id": player.player_id,
            "nickname": player.nickname,
            "role": "Captain",
            "team_id": data.team_id,
            "team_name": names.team_name,
            "game_id": data.game_id,
            "game_name": names.game_name,
        }

    async def demote_player(self, db: AsyncSession, player_id: int, data: PlayerTeamActionIn):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        gt = await self._check_team_and_game(db, data.team_id, data.game_id)

        tp = await PlayerRepository.get_active_membership_in_game_team(db, player_id, gt.game_team_id)
        if tp is None:
            raise HTTPException(status_code=409, detail="Гравець не в команді")

        if tp.team_role != "Captain":
            raise HTTPException(status_code=409, detail="Гравець не є капітаном")

        await TeamsRepository.demote_player(db, tp)
        names = await TeamsRepository.get_team_and_game_names(db, data.team_id, data.game_id)

        return {
            "player_id": player.player_id,
            "nickname": player.nickname,
            "role": "Player",
            "team_id": data.team_id,
            "team_name": names.team_name,
            "game_id": data.game_id,
            "game_name": names.game_name,
        }

    async def delete_player(self, db: AsyncSession, player_id: int):
        player = await PlayerRepository.get_player_info(db, player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Гравця не існує")

        result = {
            "player_id": player.player_id,
            "nickname": player.nickname,
            "first_name": player.first_name,
            "last_name": player.last_name,
            "date_of_birth": player.date_of_birth,
            "country": player.country,
        }
        await PlayerRepository.delete_player(db, player)
        return result
