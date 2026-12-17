from pydantic import BaseModel, ConfigDict
from models import CountryEnum
from datetime import date
from models import RoleEnum

class CreateTeamIn(BaseModel):
    team_name: str
    team_country: CountryEnum

class NewPlayerInTeam(BaseModel):
    player_id : int
    role : RoleEnum = "Player"
    join_date : date = date.today()

class NewTeamGameIn(BaseModel):
    game_id: int
    players: list[NewPlayerInTeam]


