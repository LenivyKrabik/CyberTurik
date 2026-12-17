from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from models.Tournament import TournamentStatus


class PrizeCreate(BaseModel):
    place: int = Field(..., gt=0)
    prize: str = Field(..., min_length=1)


class SponsorCreate(BaseModel):
    sponsor_name: str = Field(..., min_length=1, max_length=100)
    budget: Decimal = Field(..., gt=0)


class OrginizerCreate(BaseModel):
    orginizer_name:str=Field(...,min_length=1,max_length=34)


class TournamentCreateRequest(BaseModel):
    game_id: int
    orginizer_id: int
    tournament_name: str = Field(..., min_length=3)
    start_date: datetime
    status: TournamentStatus = TournamentStatus.PLANNED
    prizes: List[PrizeCreate] = Field(default_factory=list)
    sponsors: List[SponsorCreate] = Field(default_factory=list)

    @field_validator("prizes")
    @classmethod
    def validate_unique_places(cls, v: List[PrizeCreate]) -> List[PrizeCreate]:
        places = [item.place for item in v]
        if len(places) != len(set(places)):
            raise ValueError("Призові місця не повинні дублюватися")
        return v


class PrizeResponse(BaseModel):
    place: int
    prize: str
    model_config = {"from_attributes": True}


class SponsorResponse(BaseModel):
    sponsor_id: int
    sponsor_name: str
    budget: Optional[Decimal]
    model_config = {"from_attributes": True}


class TournamentFullResponse(BaseModel):
    tournament_id: int
    game_id: int
    orginizer_id: int
    tournament_name: str
    start_date: datetime
    status: TournamentStatus
    prizes: List[PrizeResponse]
    sponsors: List[SponsorResponse]
    model_config = {"from_attributes": True}

class TournamentAndOrginizerCreate(BaseModel):
    orginizer_name: str=Field(...,min_length=1,max_length=100)
    game_id: int
    tournament_name: str=Field(...,min_length=3)
    start_date: datetime
    status: TournamentStatus=TournamentStatus.PLANNED
    prize: List[PrizeCreate]=Field(default_factory=list)


class SignUpTeamsIn(BaseModel):
    teams_id: List[int]


class SetPlaceIn(BaseModel):
    team_id: int
    place: int