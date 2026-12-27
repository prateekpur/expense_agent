
from datetime import date

from app import expense_service
from app.models import Expense


def add_test_expenses(db_session):
    expenses = [
        # Groceries: increased
        Expense(
            amount_cents=20000,
            category="groceries",
            description="2025 groceries",
            expense_date=date(2025, 5, 10)
        ),
        Expense(
            amount_cents=30000,
            category="groceries",
            description="2026 groceries",
            expense_date=date(2026, 5, 10)
        ),

        # Books: new category in 2026
        Expense(
            amount_cents=5000,
            category="books",
            description="2026 books",
            expense_date=date(2026, 6, 10)
        ),

        # Travel: decreased to zero in 2026
        Expense(
            amount_cents=10000,
            category="travel",
            description="2025 travel",
            expense_date=date(2025, 7, 10)
        ),

        # Utilities: unchanged
        Expense(
            amount_cents=7000,
            category="utilities",
            description="2025 utilities",
            expense_date=date(2025, 8, 10)
        ),
        Expense(
            amount_cents=7000,
            category="utilities",
            description="2026 utilities",
            expense_date=date(2026, 8, 10)
        ),
    ]

    db_session.add_all(expenses)
    db_session.commit()


def test_yearly_comparison_overall_totals(db_session):
    add_test_expenses(db_session)

    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    summary = result["yearly_summary"]

    assert summary[2026] == 42000
    assert summary[2025] == 37000
    assert summary["difference"] == 5000
    assert round(summary["percentage"], 2) == 13.51
    assert summary["trend"] == "Increase"


def test_yearly_comparison_category_increase(db_session):
    add_test_expenses(db_session)

    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    groceries = result["categories"]["groceries"]

    assert groceries[2026] == 30000
    assert groceries[2025] == 20000
    assert groceries["difference"] == 10000
    assert groceries["percentage"] == 50.0
    assert groceries["trend"] == "Increased"


def test_yearly_comparison_new_category(db_session):
    add_test_expenses(db_session)

    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    books = result["categories"]["books"]

    assert books[2026] == 5000
    assert books[2025] == 0
    assert books["difference"] == 5000
    assert books["percentage"] == "N/A (new category)"
    assert books["trend"] == "New expense category"


def test_yearly_comparison_decreased_category(db_session):
    add_test_expenses(db_session)

    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    travel = result["categories"]["travel"]

    assert travel[2026] == 0
    assert travel[2025] == 10000
    assert travel["difference"] == -10000
    assert travel["percentage"] == -100.0
    assert travel["trend"] == "Decreased"


def test_yearly_comparison_unchanged_category(db_session):
    add_test_expenses(db_session)

    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    utilities = result["categories"]["utilities"]

    assert utilities[2026] == 7000
    assert utilities[2025] == 7000
    assert utilities["difference"] == 0
    assert utilities["percentage"] == 0.0
    assert utilities["trend"] == "No change"


def test_yearly_comparison_categories_sorted(db_session):
    add_test_expenses(db_session)

    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    categories = list(result["categories"].keys())

    assert categories == [
        "groceries",
        "utilities",
        "books",
        "travel"
    ]


def test_yearly_comparison_empty_years(db_session):
    result = expense_service.yearly_category_comparison(
        2026, 2025
    )

    summary = result["yearly_summary"]

    assert summary[2026] == 0
    assert summary[2025] == 0
    assert summary["difference"] == 0
    assert summary["percentage"] is None
    assert summary["trend"] == "N/A no expenses in previous yearly"
    assert result["categories"] == {}
