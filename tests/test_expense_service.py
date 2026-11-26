from datetime import date

from app import expense_service
from app.models import Expense


def test_update_expenses():
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date.today());
    expense_service.add_expense(exp);
    exp.amount_cents = 8300
    expense_service.execute_update_query(exp=exp)
    exp_updated = expense_service.get_single_expense(exp.id)
    assert exp_updated is not None
    assert exp_updated.id == exp.id
    assert exp_updated.amount_cents == exp.amount_cents
    assert exp_updated.category == exp.category
    assert exp_updated.description == exp.description


def test_add_expenses():
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date.today());
    expense_service.add_expense(exp);
    exp_added = expense_service.get_single_expense(exp.id)
    assert exp_added is not None
    assert exp_added.id == exp.id
    assert exp_added.amount_cents == exp.amount_cents
    assert exp_added.category == exp.category
    assert exp_added.description == exp.description

def test_delete_expenses():
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date.today());
    expense_service.add_expense(exp);
    expense_service.execute_delete_query(exp=exp)
    exp_deleted = expense_service.get_single_expense(exp.id)
    assert exp_deleted is  None
