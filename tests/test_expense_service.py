from datetime import date

from app import expense_service
from app.models import Expense


def test_update_expenses():
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date.today());
    expense_service.add_expense(exp);
    exp.amount_cents = 8300
    expense_service.execute_update_query(exp=exp)
    exp_updated = expense_service.get_single_expense(exp.id)
    expenses_equal(exp, exp_updated)

def expenses_equal(exp, exp_updated):
    assert exp_updated is not None
    assert exp_updated.id == exp.id
    assert exp_updated.amount_cents == exp.amount_cents
    assert exp_updated.category == exp.category
    assert exp_updated.description == exp.description
    assert exp_updated.expense_date == exp.expense_date

def test_filter_by_dates():
    exp1 = Expense(
        amount_cents=1000,
        category="list_test",
        description="inside range",
        expense_date=date(2026, 11, 24)
    )
    exp2 = Expense(
        amount_cents=2000,
        category="list_test",
        description="outside range",
        expense_date=date(2026, 11, 20)
    )

    expense_service.add_expense(exp1)
    expense_service.add_expense(exp2)

    expenses = expense_service.get_expenses_in_date_range(
        date(2026, 11, 23),
        date(2026, 11, 26)
    )
    expense_ids = [exp.id for exp in expenses]

    assert exp1.id in expense_ids
    assert exp2.id not in expense_ids

def test_add_expenses():
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date(2026, 11, 24));
    expense_service.add_expense(exp);
    exp_added = expense_service.get_single_expense(exp.id)
    assert exp_added is not None
    expenses_equal(exp, exp_added)
    exp = Expense(amount_cents=8300, category="test2", description="test1", expense_date=date(2026, 11, 26));
    expense_service.add_expense(exp);
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date(2026, 11, 22));
    expense_service.add_expense(exp);
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date(2026, 11, 2));
    expense_service.add_expense(exp);
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date(2026, 10, 24));
    expense_service.add_expense(exp);

def test_delete_expenses():
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date.today());
    expense_service.add_expense(exp);
    expense_service.execute_delete_query(exp=exp)
    exp_deleted = expense_service.get_single_expense(exp.id)
    assert exp_deleted is  None

def test_get_by_category():
    category = "category_test"
    exp = Expense(amount_cents=8200, category=category, description="category test expense", expense_date=date.today())
    expense_service.add_expense(exp)
    expenses = expense_service.get_expenses_for_category(category)
    expense_ids = [e.id for e in expenses]
    assert exp.id in expense_ids
    assert all(e.category == category for e in expenses)

def test_group_by_category():
    category = "group_test"
    exp1 = Expense(amount_cents=1000, category=category, description="first group expense", expense_date=date.today())
    exp2 = Expense(amount_cents=2000, category=category, description="second group expense", expense_date=date.today())
    expense_service.add_expense(exp1)
    expense_service.add_expense(exp2)
    results = expense_service.group_by_category()
    category_totals = dict(results)
    assert category_totals[category] == 3000

def test_total_expenses():
    print (f"Total Expenses : ", expense_service.get_total_expenses())