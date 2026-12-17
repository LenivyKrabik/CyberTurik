from datetime import date
from typing import Optional
from pydantic import BaseModel, Field
from models.Base import CountryEnum
from models.TeamPlayer import RoleEnum


class CreatePlayerIn(BaseModel):
    nickname: str = Field(min_length=1)
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    date_of_birth: date
    country: CountryEnum


class PlayerTeamActionIn(BaseModel):
    team_id: int
    game_id: int


class JoinTeamIn(BaseModel):
    team_id: int
    game_id: int
    team_role: RoleEnum = "Player"
    join_date: date = date.today()


class ChangeTeamIn(BaseModel):
    game_id: int
    new_team_id: int
    role: RoleEnum = "Player"

