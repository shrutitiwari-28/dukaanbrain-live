from pydantic import BaseModel


class BusinessUpdate(BaseModel):
    business_type: str | None = None
    name: str | None = None
