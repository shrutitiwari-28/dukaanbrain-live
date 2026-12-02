from typing import Optional
from pydantic import BaseModel


class CustomerUpsert(BaseModel):
    id: Optional[str] = None
    name: str
    phone: str = ""
