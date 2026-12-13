from pydantic import BaseModel, ConfigDict
from models.Game import GameGenre

class CreateGameIn(BaseModel):
    game_name: str
    game_genre: GameGenre

class CreateGameOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    game_id: int
    game_name: str
    game_genre: GameGenre