from typing import List
from typing import Optional
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class Prize(Base):
    __tablename__ = "prize"
    __table_args__ = (
        CheckConstraint("place > 0", name="positive_place"),
    )

    tournament_id: Mapped[int] = mapped_column(
        ForeignKey("tournament.tournament_id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True
    )
    place: Mapped[int] = mapped_column(Integer, primary_key=True)
    prize: Mapped[str] = mapped_column(Text, nullable=False)

    tournament: Mapped["Tournament"] = relationship(back_populates="prizes")