from datetime import date
from sqlalchemy import engine, func, select
from app.models import Expense
from app.database import SessionLocal

def add_expense(expense: Expense):
    print(f"Add method : " , expense)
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

def get_monthly_expense_summary(month: int, year: int):
    startD = date(year, month, 1)
    if month == 12:
        endD = date(year + 1, 1, 1)
    else:
        endD = date(year, month + 1, 1)

    with SessionLocal() as session:
        stmt = select(Expense).where(Expense.expense_date >= startD).where(Expense.expense_date <= endD)
        return session.scalars(stmt).all()

def get_monthly_category_totals(month: int, year: int):
    startD = date(year, month, 1)
    if month == 12:
        endD = date(year + 1, 1, 1)
    else:
        endD = date(year, month + 1, 1)
    with SessionLocal() as session:
        stmt = (
            select(
                Expense.category,
                func.sum(Expense.amount_cents).label("total"),
                func.count(Expense.id).label("count")
            )
            .where(Expense.expense_date >= startD)
            .where(Expense.expense_date < endD)
            .group_by(Expense.category)
            .order_by(func.sum(Expense.amount_cents).desc())
        )
        return session.execute(stmt).all()

def compare_monthly_expenses(month1: int, year1: int, month2: int, year2: int) -> str :
    month1_cat = get_monthly_category_totals(month1, year1)
    month2_cat = get_monthly_category_totals(month2, year2)
    #Total spending:
#October: $164.00
#November: $2,009.00
#Increase: $1,845.00 (1,125%)
    total_mth1 = 0.0
    total_mth2 = 0.0
    for category_name, amount, num_records in month1_cat:
        total_mth1 = total_mth1 + amount
    for category_name, amount, num_records in month2_cat:
        total_mth2 = total_mth2 + amount
    category_comparisons = ""
    for category_name, amount, num_records in month2_cat:
    #    print(f"{category_name}: {amount} ({num_records})")
        #total_mth2 = total_mth2 + amount
        match = next((row for row in month1_cat if category_name in row), None)
        #print(f"Match : ", match)
        if (match is not None):
            percent = (amount - match[1]) / match[1] * 100
            str = f", Category : {category_name} : , Change :  {percent}"
            #print(str)
            category_comparisons = category_comparisons +  f", Category : {category_name} : , Change :  {percent}\n"
        else :
                str = (f"{category_name}: New category")
                category_comparisons = category_comparisons +  (f"{category_name}: New category\n")

    
    return (
        f"Month 1 Total: ${total_mth1 / 100:.2f}\n"
        f"Month 2 Total: ${total_mth2 / 100:.2f}\n"
        + (category_comparisons)
    )


