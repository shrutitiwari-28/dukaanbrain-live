from typing import Literal, Optional
from pydantic import BaseModel, Field

Intent = Literal["sale", "payment", "purchase", "expense", "question", "unknown"]
PayMode = Literal["cash", "upi", "credit", "partial"]


class LineInput(BaseModel):
    name: str = ""
    item_id: Optional[str] = None
    quantity: float = 1
    unit: Optional[str] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None


class TransactionInput(BaseModel):
    """Used for both the Gemini extraction and the user-confirmed payload."""
    intent: Intent = "unknown"
    customer_name: Optional[str] = None
    customer_id: Optional[str] = None
    items: list[LineInput] = Field(default_factory=list)
    total_amount: Optional[float] = None
    amount_paid: Optional[float] = None
    payment_mode: PayMode = "cash"
    note: Optional[str] = None
    category: Optional[str] = None
    transcript: Optional[str] = None
