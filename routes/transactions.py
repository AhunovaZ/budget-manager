from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from database.connection import get_session
from models.transactions import Transaction, TransactionType
from pydantic import BaseModel

transaction_router = APIRouter(tags=["Transactions"])

class TransactionCreate(BaseModel):
    amount: float
    type: TransactionType
    category_id: int
    description: str = None
    is_recurring: bool = False
    recurring_period: str = None

@transaction_router.post("/", response_model=Transaction)
async def create_transaction(transaction_data: TransactionCreate, session: Session = Depends(get_session)):
    transaction = Transaction(**transaction_data.dict(), user_id=1)
    
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction

@transaction_router.get("/", response_model=List[Transaction])
async def get_transactions(session: Session = Depends(get_session)):
    statement = select(Transaction).where(Transaction.user_id == 1)
    transactions = session.exec(statement).all()
    return transactions

@transaction_router.get("/{transaction_id}", response_model=Transaction)
async def get_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@transaction_router.delete("/{transaction_id}")
async def delete_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    session.delete(transaction)
    session.commit()
    return {"message": "Transaction deleted successfully"}
