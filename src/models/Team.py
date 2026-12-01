from typing import List
from typing import Optional
from sqlalchemy import (
    Identity,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class Team(Base):
    __tablename__ = "team"

    team_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    team_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    country: Mapped[CountryEnum] = mapped_column(pg_enum(CountryEnum, "country_enum"), nullable=False)

    game_teams: Mapped[List["GameTeam"]] = relationship(back_populates="team")