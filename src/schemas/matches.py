from datetime import datetime
from pydantic import BaseModel, ConfigDict
from models.GameMatch import MatchStatus


class MatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    match_id: int
    tournament_id: int
    team1_id: int
    team2_id: int
    status: MatchStatus
    winner_id: int | None = None


class CreateMatchIn(BaseModel):
    tournament_id: int
    team1_id: int
    team2_id: int
    match_date: datetime


class CreateMatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    match_id: int
    tournament_id: int
    team1_id: int
    team2_id: int
    match_date: datetime


class SetMatchWinnerIn(BaseModel):
    team_id: int

