from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class Transaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    amount: float
    type: TransactionType
    category_id: int = Field(foreign_key="category.id")
    user_id: int = Field(foreign_key="user.id")
    description: Optional[str] = None
    date: datetime = Field(default_factory=datetime.now)
    is_recurring: bool = Field(default=False)
    recurring_period: Optional[str] = None
