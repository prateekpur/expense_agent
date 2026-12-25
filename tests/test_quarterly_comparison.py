
from datetime import date

from app import expense_service
from app.models import Expense


def add_quarterly_test_expenses(db_session):
    expenses = [
        # Q1 2026: Groceries $200
        Expense(
            amount_cents=20000,
            category="groceries",
            description="Q1 groceries",
            expense_date=date(2026, 2, 10)
        ),

        # Q4 2026: Groceries $300
        Expense(
            amount_cents=30000,
            category="groceries",
            description="Q4 groceries",
            expense_date=date(2026, 11, 10)
        ),

        # Q1 2026: Travel $100
        Expense(
            amount_cents=10000,
            category="travel",
            description="Q1 travel",
            expense_date=date(2026, 3, 10)
        ),

        # Q4 2026: Books $50 (new category in Q4)
        Expense(
            amount_cents=5000,
            category="books",
            description="Q4 books",
            expense_date=date(2026, 12, 10)
        ),

        # Utilities: Same spending in both quarters
        Expense(
            amount_cents=7000,
            category="utilities",
            description="Q1 utilities",
            expense_date=date(2026, 1, 15)
        ),
        Expense(
            amount_cents=7000,
            category="utilities",
            description="Q4 utilities",
            expense_date=date(2026, 10, 15)
        ),

        # Q2 and Q3 expenses for date filtering tests
        Expense(
            amount_cents=15000,
            category="shopping",
            description="Q2 shopping",
            expense_date=date(2026, 4, 15)
        ),
        Expense(
            amount_cents=25000,
            category="shopping",
            description="Q3 shopping",
            expense_date=date(2026, 7, 15)
        ),
    ]

    db_session.add_all(expenses)
    db_session.commit()


def test_quarterly_comparison_overall_totals(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 1, 4)
    summary = result["quarterly_summary"]
    assert summary[1] == 37000
    assert summary[4] == 42000
    assert summary["difference"] == -5000
    assert round(summary["percentage"], 2) == -11.9
    assert summary["trend"] == "Decrease"

def test_quarterly_comparison_category_increase(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 4, 1)
    groceries = result["categories"]["groceries"]
    assert groceries[4] == 30000
    assert groceries[1] == 20000
    assert groceries["difference"] == 10000
    assert groceries["percentage"] == 50.0
    assert groceries["trend"] == "Increased"

def test_quarterly_comparison_category_decrease(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 1, 4)
    groceries = result["categories"]["groceries"]
    assert groceries["difference"] == -10000
    assert groceries["percentage"] == -33.333333333333336
    assert groceries["trend"] == "Decreased"

def test_quarterly_comparison_new_category(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 4, 1)
    books = result["categories"]["books"]
    assert books[4] == 5000
    assert books[1] == 0
    assert books["difference"] == 5000
    assert books["percentage"] == "N/A (new category)"
    assert books["trend"] == "New expense category"

def test_quarterly_comparison_no_spending_current_quarter(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 1, 4)
    books = result["categories"]["books"]
    assert books[1] == 0
    assert books[4] == 5000
    assert books["difference"] == -5000
    assert books["percentage"] == -100.0
    assert books["trend"] == "Decreased"


def test_quarterly_comparison_no_change(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 4, 1)
    utilities = result["categories"]["utilities"]
    assert utilities[4] == 7000
    assert utilities[1] == 7000
    assert utilities["difference"] == 0
    assert utilities["percentage"] == 0.0
    assert utilities["trend"] == "No change"


def test_quarterly_comparison_empty_quarters(db_session):
    result = expense_service.quarterly_category_comparison(2026, 1, 4)
    summary = result["quarterly_summary"]
    assert summary[1] == 0
    assert summary[4] == 0
    assert summary["difference"] == 0
    assert summary["percentage"] is None
    assert summary["categories"] == {} if "categories" in summary else True
    assert result["categories"] == {}


def test_quarterly_comparison_q2_vs_q3(db_session):
    add_quarterly_test_expenses(db_session)
    result = expense_service.quarterly_category_comparison(2026, 3, 2)
    shopping = result["categories"]["shopping"]
    assert shopping[3] == 25000
    assert shopping[2] == 15000
    assert shopping["difference"] == 10000
    assert round(shopping["percentage"], 2) == 66.67
    assert shopping["trend"] == "Increased"
