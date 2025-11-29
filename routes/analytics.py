from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func
from database.connection import get_session
from models.transactions import Transaction, TransactionType
from models.categories import Category
import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime, timedelta

analytics_router = APIRouter(tags=["Analytics"])

@analytics_router.get("/stats")
async def get_financial_stats(session: Session = Depends(get_session)):
    current_month = datetime.now().replace(day=1)
    
    income_stmt = select(func.sum(Transaction.amount)).where(
        Transaction.type == TransactionType.INCOME,
        Transaction.user_id == 1,
        Transaction.date >= current_month
    )
    
    expense_stmt = select(func.sum(Transaction.amount)).where(
        Transaction.type == TransactionType.EXPENSE,
        Transaction.user_id == 1,
        Transaction.date >= current_month
    )
    
    total_income = session.exec(income_stmt).first() or 0
    total_expense = session.exec(expense_stmt).first() or 0
    balance = total_income - total_expense
    
    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "period": "current_month"
    }

@analytics_router.get("/expenses-by-category")
async def get_expenses_by_category(session: Session = Depends(get_session)):
    current_month = datetime.now().replace(day=1)
    
    statement = select(
        Category.name, 
        func.sum(Transaction.amount).label('total')
    ).join(
        Transaction, Transaction.category_id == Category.id
    ).where(
        Transaction.type == TransactionType.EXPENSE,
        Transaction.user_id == 1,
        Transaction.date >= current_month
    ).group_by(Category.name)
    
    results = session.exec(statement).all()
    
    categories = []
    amounts = []
    for name, total in results:
        categories.append(name)
        amounts.append(float(total))
    
    return {
        "categories": categories,
        "amounts": amounts
    }

@analytics_router.get("/chart/expenses")
async def get_expense_chart(session: Session = Depends(get_session)):
    data = await get_expenses_by_category(session)
    
    plt.figure(figsize=(10, 8))
    plt.pie(data['amounts'], labels=data['categories'], autopct='%1.1f%%', startangle=90)
    plt.title('Расходы по категориям')
    plt.axis('equal')
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode()
    buf.close()
    plt.close()
    
    return {"chart": f"data:image/png;base64,{image_base64}"}
