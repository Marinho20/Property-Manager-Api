from decimal import Decimal
from enum import Enum
from datetime import date
from pydantic import BaseModel, PositiveInt

from APP.Schemas.money import MoneyAmount


class BillType(str, Enum):
    WATER = "WATER"
    ELECTRICITY = "ELECTRICITY"
    GAS = "GAS"
    INTERNET = "INTERNET"


class UtilityBillBase(BaseModel):
    property_id: int
    type: BillType
    total_amount: Decimal
    reference_month: date


class UtilityBillCreate(UtilityBillBase):
    total_amount: MoneyAmount
    property_id: PositiveInt


class UtilityBillResponse(UtilityBillBase):
    id: int