from datetime import date
from sqlalchemy import engine, func, select
from app.models import Expense
from app.database import SessionLocal

def add_expense(expense: Expense):
    execute_add_query(exp=expense);

def list_expense() -> list[Expense]:
    return execute_read_query_alchemy()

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
            return True

def execute_delete_query(exp_id: int):
    with SessionLocal() as session:
        updated_exp = session.get(Expense, exp_id)
        if updated_exp:
            session.delete(updated_exp)
            session.commit()
            return True

def execute_read_query_alchemy() -> list[Expense]:
    with SessionLocal() as session:
        stmt = select(Expense)
        all_expenses = session.scalars(stmt).all()
        expenses = []
        for exp in all_expenses:
            #print("All expenses:", exp)
            expenses.append(exp)
        return expenses

def get_single_expense(id: int) -> Expense | None : 
    with SessionLocal() as session:
        expense = session.get(Expense, id)
        return expense

def get_expenses_for_category(category: str) -> list[Expense]:
    with SessionLocal() as session:
        stmt = select(Expense).where(Expense.category == category)
        all_expenses = session.scalars(stmt).all()
        expenses = []
        for exp in all_expenses:
            expenses.append(exp)
        return expenses

def get_expenses_in_date_range(startD: date, endD: date) -> list[Expense]:
    with SessionLocal() as session:
        stmt = select(Expense).where(Expense.expense_date >= startD).where(Expense.expense_date <= endD)
        all_expenses = session.scalars(stmt).all()
        expenses = []
        for exp in all_expenses:
            expenses.append(exp)
        return expenses

def get_total_expenses() -> int:
    with SessionLocal() as session:
        stmt = select(func.sum(Expense.amount_cents))
        total = session.scalar(stmt)
        return total or 0

def group_by_category():
    with SessionLocal() as session:
        stmt = (select (Expense.category, func.sum(Expense.amount_cents).label("Total")).group_by(Expense.category))
        results = session.execute(stmt).all()
        return results    

def get_largest_expense():
    with SessionLocal() as session:
        expense = (
            session.query(Expense)
            .order_by(Expense.amount_cents.desc())
            .first()
        )

        return expense