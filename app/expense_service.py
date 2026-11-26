from datetime import date
from sqlalchemy import engine, select
from app.models import Expense
from app.database import SessionLocal

def add_expense(expense: Expense):
    execute_add_query(exp=expense);

def list_expense():
    execute_read_query_alchemy()

def execute_add_query(exp: Expense):
    with SessionLocal() as session:
        session.add(exp)
        session.commit()

def execute_update_query(exp: Expense):
    with SessionLocal() as session:
        updated_exp = session.get(Expense, exp.id)
        if updated_exp:
            updated_exp.description = exp.description
            updated_exp.category = exp.category
            updated_exp.amount_cents = exp.amount_cents
            updated_exp.expense_date = exp.expense_date
            session.commit()

def execute_delete_query(exp: Expense):
    with SessionLocal() as session:
        updated_exp = session.get(Expense, exp.id)
        if updated_exp:
            session.delete(updated_exp)
            session.commit()

def execute_read_query_alchemy():
    with SessionLocal() as session:
        stmt = select(Expense)
        all_expenses = session.scalars(stmt).all()

        for exp in all_expenses:
            print("All expenses:", exp)

def get_single_expense(id: int) -> Expense | None : 
    with SessionLocal() as session:
        expense = session.get(Expense, id)
        return expense

