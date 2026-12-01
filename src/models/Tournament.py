from typing import List
from datetime import datetime
from sqlalchemy import (
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Text,
    text,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from models.Base import *

class TournamentStatus(str, enum.Enum):
    PLANNED = "planned"
    IN_WORKS = "in works"
    HAPPENING = "happening"
    DONE = "done"
    CANCELLED = "cancelled"

class Tournament(Base):
    __tablename__ = "tournament"
    __table_args__ = (
        Index("idx_tournament_name", "tournament_name"),
    )

    tournament_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    game_id: Mapped[int] = mapped_column(
        ForeignKey("game.game_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    orginizer_id: Mapped[int] = mapped_column(
        ForeignKey("orginizer.orginizer_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    tournament_name: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[TournamentStatus] = mapped_column(
        pg_enum(TournamentStatus, "tournament_status"),
        nullable=False,
        server_default=text("'planned'"),
    )

    game: Mapped["Game"] = relationship(back_populates="tournaments")
    orginizer: Mapped["Orginizer"] = relationship(back_populates="tournaments")
    matches: Mapped[List["GameMatch"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    prizes: Mapped[List["Prize"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    participations: Mapped[List["TournamentParticipation"]] = relationship(
        back_populates="tournament", cascade="all, delete-orphan"
    )
    sponsors: Mapped[List["Sponsor"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")