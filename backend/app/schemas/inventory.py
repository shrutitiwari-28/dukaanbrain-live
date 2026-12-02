from typing import Optional
from pydantic import BaseModel, Field


class ItemUpsert(BaseModel):
    id: Optional[str] = None
    name: str
    unit: str = "kg"
    stock: float = Field(0, ge=0)
    reorder_level: float = Field(0, ge=0)
    price: float = Field(0, ge=0)
    cost: float = Field(0, ge=0)
    aliases: list[str] = []
