from decimal import Decimal
from typing import Optional
from sqlalchemy import (
    ForeignKey,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class Sponsor(Base):
    __tablename__ = "sponsor"

    sponsor_id: Mapped[int] = mapped_column(Integer, primary_key=True)  # SERIAL
    sponsor_name: Mapped[str] = mapped_column(String(100), nullable=False)
    budget: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    tournament_id: Mapped[int] = mapped_column(
        ForeignKey("tournament.tournament_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )

    tournament: Mapped["Tournament"] = relationship(back_populates="sponsors")