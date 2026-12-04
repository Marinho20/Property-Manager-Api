from decimal import Decimal
from enum import Enum
from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field, PositiveInt

from APP.Schemas.money import MoneyAmount


class RoomStatus(str, Enum):
    """
    Mirrors the ENUM values defined on the rooms table in MySQL.
    """
    AVAILABLE = "AVAILABLE"
    OCCUPIED = "OCCUPIED"
    MAINTENANCE = "MAINTENANCE"


class RoomBase(BaseModel):
    property_id: int
    name: str
    monthly_rent: Decimal
    has_private_bathroom: bool = False


class RoomCreate(RoomBase):
    monthly_rent: MoneyAmount
    property_id: PositiveInt
    name: str = Field(min_length=1, max_length=50)


class RoomResponse(RoomBase):
    id: int
    status: RoomStatus
    created_at: datetime


class RoomStatusUpdate(BaseModel):
    """
    Shape of the data required to update only the status of a room.
    """
    status: Literal[RoomStatus.AVAILABLE, RoomStatus.MAINTENANCE]
