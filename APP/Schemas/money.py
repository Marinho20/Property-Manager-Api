from decimal import Decimal
from typing import Annotated

from pydantic import Field


MoneyAmount = Annotated[
    Decimal, Field(ge=0, le=Decimal("999999.99"), max_digits=8, decimal_places=2)
]
