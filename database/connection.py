from sqlmodel import SQLModel, Session, create_engine
import os

# Создаем папку для базы данных если нет
os.makedirs("database", exist_ok=True)

database_url = "sqlite:///database/budget.db"
engine = create_engine(database_url, echo=True, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
