from typing import List
from typing import Optional
from sqlalchemy import (
    ForeignKey,
    Integer,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class TournamentParticipation(Base):
    __tablename__ = "tournament_participation"
    __table_args__ = (
        Index("idx_tournament_participation", "game_team_id", "tournament_id"),
    )

    tournament_id: Mapped[int] = mapped_column(
        ForeignKey("tournament.tournament_id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True
    )
    place: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_team_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("game_team.game_team_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=True
    )

    tournament: Mapped["Tournament"] = relationship(back_populates="participations")
    game_team: Mapped[Optional["GameTeam"]] = relationship(back_populates="tournament_participations")