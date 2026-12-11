from datetime import date, datetime

from app import expense_service
from langchain_core.tools import tool

from app.models import Expense

@tool
def get_total_expenses() -> str:
    """Get the total expenses."""
    total =  expense_service.get_total_expenses()
    return f"Total expenses: ${total / 100:.2f}"

@tool
def get_total_expenses_by_category(category: str) -> str:
    """Get the total expenses for category."""
    if (category is None):
        print("Category is not passed")
        return ""
    clean_category = category.lower().strip()
    if not clean_category :
        print("Category is not passed")
        return ""
    total = 0.0
    result = ""
    all_expenses =  expense_service.get_expenses_for_category(clean_category)
    if (len(all_expenses) == 0):
        return f"No expenses found for category: {clean_category}"
    for i ,expense in enumerate(all_expenses):
        total = total + expense.amount_cents
    result = format_expenses(all_expenses)
    return f"Total Expenses : ${total / 100:.2f}. \nExpense Details :\n  {result}"

@tool
def get_expenses_by_date_range(start: str, end: str) -> str:
    """ Get expenses between date range"""
    try:
        start_date = parse_string_to_date(start)
        end_date = parse_string_to_date(end)
    except ValueError:
        return "Dates are invalid. Enter correct dates"
    if start_date > end_date:
        return f"Invalid date range: start date is after end date. Please provide valid dates."

    result = ""
    all_expenses = expense_service.get_expenses_in_date_range(start_date, end_date)
    total = 0.0
    if not all_expenses:
        return f"There are no expenses between dates {start_date} and {end_date}"
    total =sum(expense.amount_cents for expense in all_expenses)
    result = format_expenses(all_expenses)
    return f"Total Expenses : ${total / 100:.2f}. \nExpense Details :\n  {result}"

def parse_string_to_date(date_str: str) -> date:
    clean_str = date_str.strip()
    try:
        return datetime.strptime(clean_str, "%Y-%m-%d").date()
    except ValueError:
        pass
    try:
        return datetime.strptime(clean_str, "%m-%d-%Y").date()
    except ValueError:
        pass
    try:
        current_year = datetime.now().year
        return datetime.strptime(f"{clean_str} {current_year}", "%B %d %Y").date()
    except ValueError:
        pass
    try:
        return datetime.strptime(f"{clean_str}", "%B %d %Y").date()
    except ValueError:
        raise ValueError(f"Date '{date_str}' does not match 'Month Date' , 'MM-DD-YYYY' or 'Month Date Year")

@tool
def list_all_expenses() -> str:
    """List all expense records with date, amount, category, and description.
    Use this when the user asks to show or list all expenses or requests expense details."""
    total = 0.0
    str = """
        All Expenses
        ---------------------------------------------------------
        ID   Amount         Category        Description     Date
        ---------------------------------------------------------
        """
    all_expenses =  expense_service.list_expense()
    for i ,expense in enumerate(all_expenses):
        total = total + expense.amount_cents
    str = str + format_expenses(all_expenses)
    return f"Expense Details :\n  {str} \n Total Expenses : ${total / 100:.2f}. \n  Number of Records : {len(all_expenses)}"

def format_expenses(all_expenses: list[Expense]) -> str:
    str = ""
    for i ,expense in enumerate(all_expenses):
        str = str + f"{expense.id} | {expense.amount_cents / 100:.2f} | {expense.category} | {expense.description} | {expense.expense_date} \n"
    return str

@tool
def get_largest_expense() -> str:
    """ List largest expense
    Use this when the uses asks to show or list largest expense"""
    expense = expense_service.get_largest_expense()
    if expense is None:
        return "No expenses found in the database."    
    return f"{expense.id} | {expense.amount_cents / 100:.2f} | {expense.category} | {expense.description} | {expense.expense_date} \n"    

@tool
def add_expense(amount: float, category: str, description: str, expense_date: str) -> str:
    """Add a new expense to the database."""
    if amount <= 0:
        return "Invalid amount"
    expense_d = parse_string_to_date(expense_date)
    exp = Expense(amount_cents=amount*100, category=category, description=description, expense_date=expense_d);
    expense_service.add_expense(exp)
    return f"{exp.amount_cents / 100:.2f} | {exp.category} | {exp.description} | {exp.expense_date} \n" 

@tool
def update_expense(exp_id:int, amount: float, category: str, description: str, expense_date: str) -> str:
    """Update an expense to the database."""
    if amount <= 0:
        return "Invalid amount"
    expense_d = parse_string_to_date(expense_date)
    exp = Expense(id=exp_id, amount_cents=amount*100, category=category, description=description, expense_date=expense_d);
    expense_service.execute_update_query(exp)
    return f"{exp.amount_cents / 100:.2f} | {exp.category} | {exp.description} | {exp.expense_date} \n" 

@tool
def delete_expense(exp_id:int) -> str:
    """Update an expense to the database."""
    deleted = expense_service.execute_delete_query(exp_id)
    if not deleted:
        return f"Expense ID {exp_id} not found."
    return f"Expense ID {exp_id} successfully deleted."

@tool
def get_monthly_expense_summary(month: int, year: int) -> str:
    """ get expenses for a month"""
    all_expenses = expense_service.get_monthly_expense_summary(month, year)
    total = 0.0
    str = """
        All Expenses
        ---------------------------------------------------------
        ID   Amount         Category        Description     Date
        ---------------------------------------------------------
        """
    for i ,expense in enumerate(all_expenses):
        total = total + expense.amount_cents
    str = str + format_expenses(all_expenses)
    return f"Expense Details :\n  {str} \n Total Expenses : ${total / 100:.2f}. \n  Number of Records : {len(all_expenses)}"

@tool
def get_monthly_category_totals(month: int, year: int):
    """ get summary of category totals for a month"""
    all_expenses = expense_service.get_monthly_category_totals(month, year)
    total = 0.0
    str = """
        All Expenses
        ---------------------------------------------------------
        ID   Amount         Category        Description     Date
        ---------------------------------------------------------
        """
    for category, amount ,test in all_expenses:
        total = total + amount
    return f"Expense Details :\n  {all_expenses} \n Total Expenses : ${total / 100:.2f}. \n  Number of Records : {len(all_expenses)}"

@tool
def compare_monthly_expenses(month1: int, year1: int, month2: int, year2: int) -> str:
    """Compare total expenses and category-wise spending between
    two specified months.

    Use this tool whenever the user asks to:
    - Compare two months.
    - Identify categories with the highest increase or decrease.
    - Find new or discontinued spending categories.
    - Calculate month-over-month percentage changes.
    """
    return expense_service.compare_monthly_expenses(month1, year1, month2, year2)