from pydantic import BaseModel
from datetime import datetime
from models.Tournament import TournamentStatus
class OrgTourPost(BaseModel):
    orginizer_name: str
    game_id: int
    tournament_name: str
    start_date: datetime
    status: TournamentStatus