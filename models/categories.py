from sqlmodel import SQLModel, Field
from typing import Optional
from enum import Enum

class CategoryType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    type: CategoryType
    user_id: int = Field(foreign_key="user.id")
    description: Optional[str] = None
    color: str = Field(default="#007bff")
