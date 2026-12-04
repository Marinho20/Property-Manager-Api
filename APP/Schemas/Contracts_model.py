from decimal import Decimal
from enum import Enum
from datetime import date, datetime
from pydantic import BaseModel, PositiveInt, model_validator

from APP.Schemas.money import MoneyAmount


class ContractStatus(str, Enum):
    ACTIVE = "ACTIVE"
    TERMINATED = "TERMINATED"


class ContractBase(BaseModel):
    user_id: int
    room_id: int
    start_date: date
    end_date: date
    deposit_amount: Decimal


class ContractCreate(ContractBase):
    deposit_amount: MoneyAmount
    user_id: PositiveInt
    room_id: PositiveInt

    @model_validator(mode="after")
    def validate_date_order(self) -> "ContractCreate":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class ContractResponse(ContractBase):
    id: int
    status: ContractStatus
    created_at: datetime


class ContractStatusUpdate(BaseModel):
    status: ContractStatus