from typing import List
from datetime import datetime
from sqlalchemy import (
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from models.Base import *

class MatchStatus(str, enum.Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in progress"
    FINISHED = "finished"
    CANCELLED = "cancelled"

class GameMatch(Base):
    __tablename__ = "game_match"

    game_match_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    tournament_id: Mapped[int] = mapped_column(
        ForeignKey("tournament.tournament_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    status: Mapped[MatchStatus] = mapped_column(
        pg_enum(MatchStatus, "match_status"),
        nullable=False,
        server_default=text("'planned'"),
    )
    match_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    tournament: Mapped["Tournament"] = relationship(back_populates="matches")
    participants: Mapped[List["MatchParticipant"]] = relationship(
        back_populates="game_match", cascade="all, delete-orphan"
    )