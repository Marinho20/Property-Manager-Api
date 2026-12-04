from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, PositiveInt, field_validator


class MaintenanceStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"


class MaintenancePriority(str, Enum):
    LOW = "LOW"
    HIGH = "HIGH"


class MaintenanceRequestBase(BaseModel):
    user_id: int
    room_id: int
    description: str
    priority: MaintenancePriority = MaintenancePriority.LOW


class MaintenanceRequestCreate(MaintenanceRequestBase):
    user_id: PositiveInt
    room_id: PositiveInt
    description: str = Field(min_length=1, max_length=65_535)

    @field_validator("description")
    @classmethod
    def validate_description_size(cls, description: str) -> str:
        if len(description.encode("utf-8")) > 65_535:
            raise ValueError("description must fit in 65535 UTF-8 bytes")
        return description


class MaintenanceRequestResponse(MaintenanceRequestBase):
    id: int
    status: MaintenanceStatus
    created_at: datetime


class MaintenanceStatusUpdate(BaseModel):
    status: MaintenanceStatus