from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from models.Base import CountryEnum
from repositories.teams import TeamsRepository
from repositories.games import GamesRepository
from repositories.player import PlayerRepository
from schemas.teams import CreateTeamIn, NewTeamGameIn, NewPlayerInTeam

class TeamsService:
    async def search_teams(self, db: AsyncSession, name: str | None = None, country: CountryEnum | None = None, limit: int = 20, offset: int = 0):
        if len(name) == 0:
            name= None
        answer = await TeamsRepository.serach_teams(db, name, country, limit, offset)
        if len(answer) == 0:
            raise HTTPException(status_code=406, detail="Немає команд які задовольняють критерії")
        return answer

    async def get_team_info(self, db: AsyncSession, team_id: int):
        answer = await TeamsRepository.get_team_info(db, team_id)
        if len(answer) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")

        games = []
        for game in answer:
            if game.Game:
                games.append({
                    "game_id" : game.Game.game_id,
                    "game_name" : game.Game.game_name,
                    "game_genre" : game.Game.game_genre
                    }
                )

        
        return {
            "team_id" : answer[0].Team.team_id,
            "team_name" : answer[0].Team.team_name,
            "country" : answer[0].Team.country,
            "games" : games
        }

    async def get_game_team_info(self, db: AsyncSession, team_id:int, game_id: int):
        team_check = await TeamsRepository.get_team_info(db, team_id)
        if len(team_check) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")
        game_check = await GamesRepository.game_id_exist(db, game_id)
        if game_check is None:
            raise HTTPException(status_code=404, detail="Гри не існує")
        answer = await TeamsRepository.get_game_team_info(db, team_id, game_id)
        if len(answer) == 0:
            raise HTTPException(status_code=406, detail="Команда не приймає участі у цій грі")

        players = []
        for player in answer:
            if player.Player and player.Player.nickname:
                players.append({
                    "player_id": player.Player.player_id,
                    "nickname": player.Player.nickname,
                    "role": player.TeamPlayer.team_role,
                    "join_date": player.TeamPlayer.join_date
                    })
            else:
                raise HTTPException(status_code=406, detail="Команда не приймає участі у цій грі зараз")

        return {
            "team_id": answer[0].Team.team_id,
            "team_name": answer[0].Team.team_name,
            "game_id": answer[0].Game.game_id,
            "game_name": answer[0].Game.game_name,
            "players": players
        }

    async def create_team(self, db: AsyncSession, team_data: CreateTeamIn):
        team_data.team_name = team_data.team_name.strip()
        if len(team_data.team_name) == 0:
            raise HTTPException(status_code=422, detail="Назва не може бути порожньою")

        exist = await TeamsRepository.check_team_exist(db, team_data.team_name)

        if exist:
            raise HTTPException(status_code=409, detail="Команда вже існує")

        return await TeamsRepository.create_team(db, team_data)

    async def create_game_team(self, db: AsyncSession, team_id: int, game_team_data: NewTeamGameIn):
        if len(game_team_data.players) == 0:
            raise HTTPException(status_code=422, detail="Немає гравців")
        # No fancy O(log n) today
        inList = set()
        for guy in game_team_data.players:
            if guy.player_id in inList:
                raise HTTPException(status_code=422, detail="Гравці повторюються")
            else:
                inList.add(guy.player_id)

        exist = await TeamsRepository.get_team_info(db, team_id)
        if len(exist) == 0:
            raise HTTPException(status_code=404, detail="Команди не існує")
        game_check = await GamesRepository.game_id_exist(db, game_team_data.game_id)
        if game_check is None:
            raise HTTPException(status_code=404, detail="Гри не існує")
        for guy in game_team_data.players:
            exist = await PlayerRepository.get_player_info(db, guy.player_id)
            if exist is None:
                raise HTTPException(status_code=404, detail=f"Player_id: {guy.player_id} гравця не існує")
        check = await TeamsRepository.check_game_team_exist(db, team_id, game_team_data.game_id)
        if check is not None:
            raise HTTPException(status_code=409, detail="Команда вже має склад для цієї гри")

        await TeamsRepository.create_game_team(db, team_id, game_team_data)
        return

    async def get_last_active(self, db: AsyncSession, team_id: int, game_id: int):
        row = await TeamsRepository.get_last_active(db, team_id, game_id)
        if not row:
            raise HTTPException(status_code=404, detail="Команди не існує або гри не існує")
        return {
            "game_id": row.game_id,
            "game_name": row.game_name,
            "team_id": row.team_id,
            "team_name": row.team_name,
            "last_active": row.last_active.date() if row.last_active else None
        }
