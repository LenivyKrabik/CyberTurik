from typing import List
from typing import Optional
from sqlalchemy import (
    Identity,
    Integer,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from models.Base import *

class GameGenre(str, enum.Enum):
    FPS = "FPS"
    STRATEGY = "strategy"
    RTS = "RTS"
    CARD_GAME = "card game"
    MOBA = "MOBA"
    OTHER = "other"

class Game(Base):
    __tablename__ = "game"

    game_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    game_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    game_genre: Mapped[GameGenre] = mapped_column(
        pg_enum(GameGenre, "game_genre"),
        nullable=False,
        server_default=text("'other'"),
    )

    game_teams: Mapped[List["GameTeam"]] = relationship(back_populates="game")
    tournaments: Mapped[List["Tournament"]] = relationship(back_populates="game")