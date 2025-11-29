from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Budget(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    category_id: int = Field(foreign_key="category.id")
    amount: float
    period: str = Field(default="monthly")
    start_date: datetime = Field(default_factory=datetime.now)
    end_date: Optional[datetime] = None
