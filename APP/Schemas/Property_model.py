from pydantic import BaseModel, Field
from datetime import datetime

class PropertyBase(BaseModel):
    name: str
    city: str
    address: str

class createProperty(PropertyBase):
    name: str = Field(min_length=1, max_length=150)
    city: str = Field(min_length=1, max_length=100)
    address: str = Field(min_length=1, max_length=255)

class PropertyResponse(PropertyBase):
    id: int
    created_at: datetime

    