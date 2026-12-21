from datetime import date

from app import expense_service
from app.models import Expense


def test_update_expenses(db_session):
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

def test_filter_by_dates(sample_expenses):
    expenses = expense_service.get_expenses_in_date_range(
        date(2026, 11, 23),
        date(2026, 11, 26)
    )
    expense_ids = [exp.id for exp in expenses]
    inside_range = sample_expenses[2]
    outside_range = sample_expenses[3]

    assert inside_range.id in expense_ids
    assert outside_range.id not in expense_ids

def test_add_expenses(db_session):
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

def test_delete_expenses(db_session):
    exp = Expense(amount_cents=8200, category="test", description="test1", expense_date=date.today());
    expense_service.add_expense(exp);
    expense_service.execute_delete_query(exp.id)
    exp_deleted = expense_service.get_single_expense(exp.id)
    assert exp_deleted is  None

def test_get_by_category(db_session):
    category = "category_test"
    exp = Expense(amount_cents=8200, category=category, description="category test expense", expense_date=date.today())
    expense_service.add_expense(exp)
    expenses = expense_service.get_expenses_for_category(category)
    expense_ids = [e.id for e in expenses]
    assert exp.id in expense_ids
    assert all(e.category == category for e in expenses)

def test_group_by_category(sample_expenses):
    results = expense_service.group_by_category()
    category_totals = dict(results)
    assert category_totals["group_test"] == 3000

def test_total_expenses(sample_expenses):
    expected_total = sum(expense.amount_cents for expense in sample_expenses)
    assert expense_service.get_total_expenses() == expected_total

def test_get_yearly_expense_summary(db_session, sample_expenses):
    result = expense_service.get_yearly_expense_summary(2026)
    assert result["total_amount_cents"] == 48600
    assert result["expense_count"] == 6

def test_get_yearly_category_totals(db_session, sample_expenses):
    result = expense_service.get_yearly_category_totals(2026)
    assert len(result) == 4
    assert result[0].category == "books"
    print(result[0])
    assert result[0].total_amount_cents == 18000
    assert result[0].expense_count == 1
    assert result[1].category == "groceries"
    assert result[1].total_amount_cents == 24600
    assert result[1].expense_count == 1
    assert result[2].category == "group_test"
    assert result[2].total_amount_cents == 3000
    assert result[2].expense_count == 2
    assert result[3].category == "list_test"
    assert result[3].total_amount_cents == 3000
    assert result[3].expense_count == 2

def test_get_yearly_largest_expense(sample_expenses):
    result = expense_service.get_yearly_largest_expense(2026)
    assert result is not None
    assert result.amount_cents == 24600
    assert result.category == "groceries"
    assert result.description == "November groceries"
    assert result.expense_date == date(2026, 11, 12)

def test_get_yearly_largest_expense_ignores_other_years(db_session, sample_expenses):
    expense_service.add_expense(
        Expense(
            amount_cents=99999,
            category="travel",
            description="Previous year trip",
            expense_date=date(2025, 12, 31),
        )
    )
    result = expense_service.get_yearly_largest_expense(2026)
    assert result is not None
    assert result.amount_cents == 24600
    assert result.category == "groceries"

def test_get_yearly_largest_expense_empty_year(db_session):
    result = expense_service.get_yearly_largest_expense(2027)
    assert result is None