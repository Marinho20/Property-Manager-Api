from pydantic import BaseModel, Field


class UserBase(BaseModel):
    name : str
    phone : str
    tax_id : str | None = None


class UserCreate(UserBase):
    name: str = Field(min_length=1, max_length=150)
    phone: str = Field(min_length=1, max_length=20)
    tax_id: str | None = Field(default=None, max_length=20)

class UserResponse(UserBase):
    id: int


