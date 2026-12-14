from sqlalchemy.orm import DeclarativeBase
import enum
from sqlalchemy import Enum as SAEnum

class CountryEnum(str, enum.Enum):
    USA = "USA"
    CHINA = "China"
    UKRAINE = "Ukraine"
    SWEDEN = "Sweden"
    BRAZIL = "Brazil"
    OTHER = "Other"


class Base(DeclarativeBase):
    pass

# Helper to force SQLAlchemy to use enum .value instead of .name
def pg_enum(enum_cls, pg_type_name: str):
    return SAEnum(
        enum_cls,
        name=pg_type_name,
        metadata=Base.metadata,
        values_callable=lambda obj: [e.value for e in obj],
        create_type=True,
    )