from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from database.connection import create_db_and_tables, get_session
from routes import auth, transactions, categories, budgets, analytics
from sqlmodel import Session
import json

app = FastAPI(title="Personal Budget Manager", description="Управление личными финансами")

# Монтирование статических файлов и шаблонов
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Регистрация API маршрутов
app.include_router(auth.auth_router, prefix="/api/auth")
app.include_router(transactions.transaction_router, prefix="/api/transactions")
app.include_router(analytics.analytics_router, prefix="/api/analytics")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Веб-страницы
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, session: Session = Depends(get_session)):
    from routes.analytics import get_financial_stats, get_expense_chart
    from routes.transactions import get_transactions
    
    stats = await get_financial_stats(session)
    chart_data = await get_expense_chart(session)
    recent_transactions = await get_transactions(session)
    
    # Берем только последние 5 транзакций
    recent_transactions = recent_transactions[:5] if recent_transactions else []
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "stats": stats,
        "chart_url": chart_data["chart"],
        "recent_transactions": recent_transactions
    })

@app.get("/transactions", response_class=HTMLResponse)
async def transactions_page(request: Request):
    return templates.TemplateResponse("transactions.html", {"request": request})

@app.get("/analytics", response_class=HTMLResponse)
async def analytics_page(request: Request):
    return templates.TemplateResponse("analytics.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
