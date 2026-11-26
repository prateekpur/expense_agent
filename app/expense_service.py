from datetime import date
import sqlite3

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.models import Expense
from app.database import engine

def add_expense(expense: Expense):
    query = """INSERT INTO expenses (amount_cents, category, description, expense_date)VALUES (?, ?, ?, ?)"""
    values = [expense.amount_cents, expense.category, expense.description, date.today().isoformat()]
    execute_query_alchemy(exp=expense);
    execute_read_query_alchemy();

def list_expense():
    execute_read_query_alchemy()

def execute_query_alchemy(exp: Expense):
    with Session(engine) as session:
        session.add(exp)
        session.commit()

def execute_read_query_alchemy():
    with Session(engine) as session:
        stmt = select(Expense)
        all_expenses = session.scalars(stmt).all()

        for exp in all_expenses:
            print("All expenses:", exp)