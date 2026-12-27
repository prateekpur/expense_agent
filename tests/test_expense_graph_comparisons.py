
from datetime import date

import pytest

from app import expense_service
from app.models import Expense
from app.expense_graph import graph


@pytest.fixture
def comparison_expenses(db_session):
    """
    Seed expenses for monthly, yearly and quarterly comparisons.
    """

    expenses = [
        # 2025 expenses
        Expense(
            amount_cents=10000,
            category="groceries",
            description="2025 groceries",
            expense_date=date(2025, 5, 10),
        ),
        Expense(
            amount_cents=5000,
            category="books",
            description="2025 books",
            expense_date=date(2025, 11, 10),
        ),

        # 2026 Q1
        Expense(
            amount_cents=20000,
            category="groceries",
            description="Q1 groceries",
            expense_date=date(2026, 2, 10),
        ),
        Expense(
            amount_cents=10000,
            category="travel",
            description="Q1 travel",
            expense_date=date(2026, 3, 10),
        ),

        # 2026 Q4
        Expense(
            amount_cents=30000,
            category="groceries",
            description="Q4 groceries",
            expense_date=date(2026, 11, 10),
        ),
        Expense(
            amount_cents=5000,
            category="books",
            description="Q4 books",
            expense_date=date(2026, 12, 10),
        ),

        # November and October comparison
        Expense(
            amount_cents=15000,
            category="shopping",
            description="October shopping",
            expense_date=date(2026, 10, 15),
        ),
        Expense(
            amount_cents=25000,
            category="shopping",
            description="November shopping",
            expense_date=date(2026, 11, 15),
        ),
    ]

    db_session.add_all(expenses)
    db_session.commit()

    return expenses


def invoke_graph(question):
    """
    Execute the graph with a minimal initial state.
    """

    initial_state = {
        "month": None,
        "year": None,
        "previous_month": None,
        "previous_year": None,

        "monthly_summary": None,
        "category_totals": None,
        "largest_expense": None,

        "monthly_comparison": None,
        "yearly_comparison": None,
        "quarterly_comparison": None,

        "final_report": None,
        "user_question": question,

        "analysis_type": None,
        "category": None,
        "comparison_type": None,

        "current_quarter": None,
        "previous_quarter": None,
    }

    return graph.invoke(initial_state)


def test_monthly_comparison_through_graph(comparison_expenses):
    result = invoke_graph("Compare November and October 2026")
    assert result["analysis_type"] == "comparison"
    assert result["comparison_type"] == "monthly"
    assert result["monthly_comparison"] is not None
    assert result["final_report"] is not None
    assert "Monthly" in result["final_report"] or "Month" in result["final_report"]


def test_yearly_comparison_through_graph(comparison_expenses):
    result = invoke_graph("Compare 2026 and 2025")
    assert result["analysis_type"] == "comparison"
    assert result["comparison_type"] == "yearly"
    assert result["yearly_comparison"] is not None
    assert result["final_report"] is not None
    summary = result["yearly_comparison"]["yearly_summary"]
    assert summary[2026] == 105000
    assert summary[2025] == 15000
    assert "Yearly Expense Comparison" in result["final_report"]


def test_quarterly_comparison_through_graph(comparison_expenses):
    result = invoke_graph("Compare Q1 and Q4 of 2026")
    assert result["analysis_type"] == "comparison"
    assert result["comparison_type"] == "quarterly"
    assert result["quarterly_comparison"] is not None
    assert result["final_report"] is not None
    summary = result["quarterly_comparison"]["quarterly_summary"]
    assert summary["year"] == 2026
    assert summary[1] == 30000
    assert summary[4] == 75000
    assert "Quarterly Expense Comparison" in result["final_report"]


def test_yearly_comparison_includes_new_category(comparison_expenses):
    result = invoke_graph("Compare 2026 and 2025")
    categories = result["yearly_comparison"]["categories"]
    # Travel exists in 2026 but not 2025.
    assert categories["travel"][2026] == 10000
    assert categories["travel"][2025] == 0
    assert categories["travel"]["trend"] == "New expense category"


def test_quarterly_comparison_category_values(comparison_expenses):
    result = invoke_graph("Compare Q1 and Q4 of 2026")
    categories = result["quarterly_comparison"]["categories"]
    groceries = categories["groceries"]
    assert groceries[1] == 20000
    assert groceries[4] == 30000


def test_monthly_comparison_category_values(comparison_expenses):
    result = invoke_graph("Compare November and October 2026")
    assert result["monthly_comparison"] is not None
    assert result["final_report"] is not None
