from typing import List
from typing import Optional
from sqlalchemy import (
    ForeignKey,
    Identity,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class GameTeam(Base):
    __tablename__ = "game_team"

    game_team_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    game_id: Mapped[int] = mapped_column(
        ForeignKey("game.game_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    team_id: Mapped[int] = mapped_column(
        ForeignKey("team.team_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )

    game: Mapped["Game"] = relationship(back_populates="game_teams")
    team: Mapped["Team"] = relationship(back_populates="game_teams")
    players: Mapped[List["TeamPlayer"]] = relationship(back_populates="game_team")
    match_participations: Mapped[List["MatchParticipant"]] = relationship(back_populates="game_team")
    tournament_participations: Mapped[List["TournamentParticipation"]] = relationship(back_populates="game_team")