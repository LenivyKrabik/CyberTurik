from typing import List
from typing import Optional
from sqlalchemy import (
    Boolean,
    ForeignKey,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class MatchParticipant(Base):
    __tablename__ = "match_participant"

    game_match_id: Mapped[int] = mapped_column(
        ForeignKey("game_match.game_match_id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True
    )
    game_team_id: Mapped[int] = mapped_column(
        ForeignKey("game_team.game_team_id", ondelete="RESTRICT", onupdate="CASCADE"), primary_key=True
    )
    is_winner: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True, server_default=text("NULL"))

    game_match: Mapped["GameMatch"] = relationship(back_populates="participants")
    game_team: Mapped["GameTeam"] = relationship(back_populates="match_participations")