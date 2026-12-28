
from types import SimpleNamespace

import pytest

from app import expense_graph


def create_initial_state(question):
    return {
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
        "quarterly_summary": None,
        "final_report": None,
        "user_question": question,
        "analysis_type": None,
        "category": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "quarter": None
    }


def create_parser_result(year, quarter):
    """Mock structured parser response."""

    return SimpleNamespace(
        analysis_type="summary",
        comparison_type=None,
        category=None,
        month=None,
        year=year,
        previous_month=None,
        previous_year=None,
        current_quarter=None,
        previous_quarter=None,
        quarter=quarter
    )


# --------------------------------------------------
# Test 1: Q4 2026 - Multiple expenses
# --------------------------------------------------

def test_graph_quarterly_summary_multiple_expenses(monkeypatch):

    question = "Summarize Q4 2026 expenses"

    summary_data = {
        "year": 2026,
        "quarter": "Q4",
        "summary": {
            "total_amount_cents": 521950,
            "expense_count": 83,
            "average_monthly_spending_cents": 173983.33,
            "average_expense_cents": 6288.55
        },
        "monthly_breakdown": {
            "October": {
                "expense_count": 4,
                "total_amount_cents": 32800
            },
            "November": {
                "expense_count": 43,
                "total_amount_cents": 272700
            },
            "December": {
                "expense_count": 36,
                "total_amount_cents": 216450
            }
        },
        "category_breakdown": {
            "test": {
                "total_amount_cents": 287400,
                "expense_count": 35,
                "percentage": 55.06
            }
        },
        "largest_expense": {
            "amount_cents": 8300,
            "category": "test",
            "description": "test1",
            "expense_date": "2026-11-26"
        }
    }

    monkeypatch.setattr(
        expense_graph,
        "parse_expense_request",
        lambda question: create_parser_result(2026, 4)
    )

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_quarterly_expense_summary",
        lambda year, quarter: summary_data
    )

    result = expense_graph.graph.invoke(
        create_initial_state(question)
    )

    assert result["analysis_type"] == "summary"
    assert result["year"] == 2026
    assert result["quarter"] == 4

    assert result["quarterly_summary"] == summary_data

    assert isinstance(result["final_report"], str)
    assert "Quarterly Expense Summary: Q4 2026" in result["final_report"]
    assert "Total spending: $5,219.50" in result["final_report"]
    assert "Total transactions: 83" in result["final_report"]
    assert "Amount: $83.00" in result["final_report"]


# --------------------------------------------------
# Test 2: Q1 2026 - No expenses
# --------------------------------------------------
def test_graph_quarterly_summary_no_expenses(monkeypatch):

    question = "Summarize Q1 2026 expenses"

    summary_data = {
        "year": 2026,
        "quarter": "Q1",
        "summary": {
            "total_amount_cents": 0,
            "expense_count": 0,
            "average_monthly_spending_cents": 0.0,
            "average_expense_cents": 0
        },
        "monthly_breakdown": {
            "January": {
                "expense_count": 0,
                "total_amount_cents": 0
            },
            "February": {
                "expense_count": 0,
                "total_amount_cents": 0
            },
            "March": {
                "expense_count": 0,
                "total_amount_cents": 0
            }
        },
        "category_breakdown": {}
    }

    monkeypatch.setattr(
        expense_graph,
        "parse_expense_request",
        lambda question: create_parser_result(2026, 1)
    )

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_quarterly_expense_summary",
        lambda year, quarter: summary_data
    )

    result = expense_graph.graph.invoke(
        create_initial_state(question)
    )

    assert result["analysis_type"] == "summary"
    assert result["year"] == 2026
    assert result["quarter"] == 1

    assert result["quarterly_summary"]["summary"]["expense_count"] == 0

    assert isinstance(result["final_report"], str)
    assert "Quarterly Expense Summary: Q1 2026" in result["final_report"]
    assert "Total spending: $0.00" in result["final_report"]
    assert "Total transactions: 0" in result["final_report"]
    assert "No expenses recorded." in result["final_report"]


# --------------------------------------------------
# Test 3: Q2 2024 - One expense
# --------------------------------------------------

def test_graph_quarterly_summary_single_expense(monkeypatch):

    question = "Summarize Q2 2024 expenses"

    summary_data = {
        "year": 2024,
        "quarter": "Q2",
        "summary": {
            "total_amount_cents": 4599,
            "expense_count": 1,
            "average_monthly_spending_cents": 1533.0,
            "average_expense_cents": 4599.0
        },
        "monthly_breakdown": {
            "April": {
                "expense_count": 1,
                "total_amount_cents": 4599
            },
            "May": {
                "expense_count": 0,
                "total_amount_cents": 0
            },
            "June": {
                "expense_count": 0,
                "total_amount_cents": 0
            }
        },
        "category_breakdown": {
            "groceries": {
                "total_amount_cents": 4599,
                "expense_count": 1,
                "percentage": 100.0
            }
        },
        "largest_expense": {
            "amount_cents": 4599,
            "category": "groceries",
            "description": "Walmart grocery shopping",
            "expense_date": "2024-04-27"
        }
    }

    monkeypatch.setattr(
        expense_graph,
        "parse_expense_request",
        lambda question: create_parser_result(2024, 2)
    )

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_quarterly_expense_summary",
        lambda year, quarter: summary_data
    )

    result = expense_graph.graph.invoke(
        create_initial_state(question)
    )

    assert result["analysis_type"] == "summary"
    assert result["year"] == 2024
    assert result["quarter"] == 2

    assert result["quarterly_summary"]["summary"]["expense_count"] == 1

    assert isinstance(result["final_report"], str)
    assert "Quarterly Expense Summary: Q2 2024" in result["final_report"]
    assert "Total spending: $45.99" in result["final_report"]
    assert "Total transactions: 1" in result["final_report"]
    assert "Amount: $45.99" in result["final_report"]
    assert "Walmart grocery shopping" in result["final_report"]
