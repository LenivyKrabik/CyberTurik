from datetime import date
from typing import Optional
from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from models.Base import *

class RoleEnum(str, enum.Enum):
    CAPTAIN = "Captain"
    PLAYER = "Player"

class TeamPlayer(Base):
    __tablename__ = "team_player"
    __table_args__ = (
        CheckConstraint("leave_date >= join_date", name="chk_leave_time_after_join"),
        UniqueConstraint(
            "player_id",
            "game_team_id",
            "leave_date",
            name="uq_no_double_participation",
            postgresql_nulls_not_distinct=True,
        ),
    )

    player_id: Mapped[int] = mapped_column(
        ForeignKey("player.player_id", ondelete="RESTRICT", onupdate="CASCADE"), primary_key=True
    )
    game_team_id: Mapped[int] = mapped_column(
        ForeignKey("game_team.game_team_id", ondelete="RESTRICT", onupdate="CASCADE"), primary_key=True
    )
    join_date: Mapped[date] = mapped_column(Date, primary_key=True)
    leave_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    team_role: Mapped[RoleEnum] = mapped_column(pg_enum(RoleEnum, "role_enum"), nullable=False)

    player: Mapped["Player"] = relationship(back_populates="team_history")
    game_team: Mapped["GameTeam"] = relationship(back_populates="players")
