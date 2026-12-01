from typing import List
from typing import Optional
from sqlalchemy import (
    Identity,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.Base import *

class Orginizer(Base):
    __tablename__ = "orginizer"

    orginizer_id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    orginizer_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    tournaments: Mapped[List["Tournament"]] = relationship(back_populates="orginizer")