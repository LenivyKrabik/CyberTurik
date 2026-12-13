from sqlalchemy import (
    text,
    Uuid,
    Enum
)
from sqlalchemy.orm import Mapped, mapped_column
import enum
from models.Base import *
import uuid

class APIRights(str, enum.Enum):
    regular = "regular"
    admin = "admin"

class ApiKey(Base):
    __tablename__ = "api_key"

    api_key: Mapped[uuid.UUID] = mapped_column(Uuid, 
                                               primary_key=True, 
                                               default=uuid.uuid4, 
                                               server_default=text("gen_random_uuid()")
                                               )
    rights: Mapped[APIRights] = mapped_column(Enum(APIRights, native_enum=False, length=40), 
                                        nullable=False, 
                                        default="regular", 
                                        server_default=text("'regular'")
                                        )
