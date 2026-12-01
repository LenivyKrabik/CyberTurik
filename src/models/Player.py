from typing import List
from datetime import date
from sqlalchemy import (
    Date,
    Identity,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class Player(Base):
    __tablename__ = "player"

    player_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    nickname: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    first_name: Mapped[str] = mapped_column(Text, nullable=False)
    last_name: Mapped[str] = mapped_column(Text, nullable=False)
    country: Mapped[CountryEnum] = mapped_column(pg_enum(CountryEnum, "country_enum"), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)

    team_history: Mapped[List["TeamPlayer"]] = relationship(back_populates="player")