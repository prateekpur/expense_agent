
from datetime import date

import pytest

from app import expense_service


def setup_quarterly_helpers(monkeypatch, largest_expense=None):
    """Mock the four helper methods used by quarterly summary."""

    summary = {
        "summary": {
            "total_amount_cents": 4599,
            "expense_count": 1,
            "average_monthly_spending_cents": 1533.0,
            "average_expense_cents": 4599.0
        }
    }

    monthly = {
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
        }
    }

    categories = {
        "category_breakdown": {
            "groceries": {
                "total_amount_cents": 4599,
                "expense_count": 1,
                "percentage": 100.0
            }
        }
    }

    largest = (
        {"largest_expense": largest_expense}
        if largest_expense is not None
        else {}
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_total",
        lambda year, quarter: summary
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_monthly_totals",
        lambda year, quarter: monthly
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_category_total_for_summary",
        lambda year, quarter: categories
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_largest_expense",
        lambda year, quarter: largest
    )


def test_quarterly_summary_with_one_expense(monkeypatch):

    largest_expense = {
        "amount_cents": 4599,
        "category": "groceries",
        "description": "Walmart grocery shopping",
        "expense_date": date(2024, 4, 27)
    }

    setup_quarterly_helpers(
        monkeypatch,
        largest_expense
    )

    result = expense_service.get_quarterly_expense_summary(2024, 2)

    assert result["year"] == 2024
    assert result["quarter"] == "Q2"

    assert result["summary"]["total_amount_cents"] == 4599
    assert result["summary"]["expense_count"] == 1

    assert result["monthly_breakdown"]["April"]["total_amount_cents"] == 4599

    assert result["category_breakdown"]["groceries"]["percentage"] == 100.0

    assert result["largest_expense"]["amount_cents"] == 4599
    assert result["largest_expense"]["category"] == "groceries"


def test_quarterly_summary_without_expenses(monkeypatch):

    setup_quarterly_helpers(monkeypatch)

    # Override helpers with empty-quarter results.
    monkeypatch.setattr(
        expense_service,
        "get_quarterly_total",
        lambda year, quarter: {
            "summary": {
                "total_amount_cents": 0,
                "expense_count": 0,
                "average_monthly_spending_cents": 0.0,
                "average_expense_cents": 0
            }
        }
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_monthly_totals",
        lambda year, quarter: {
            "monthly_breakdown": {
                "January": {"expense_count": 0, "total_amount_cents": 0},
                "February": {"expense_count": 0, "total_amount_cents": 0},
                "March": {"expense_count": 0, "total_amount_cents": 0}
            }
        }
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_category_total_for_summary",
        lambda year, quarter: {
            "category_breakdown": {}
        }
    )

    result = expense_service.get_quarterly_expense_summary(2026, 1)

    assert result["year"] == 2026
    assert result["quarter"] == "Q1"

    assert result["summary"]["total_amount_cents"] == 0
    assert result["summary"]["expense_count"] == 0

    assert result["category_breakdown"] == {}

    assert "largest_expense" not in result


def test_quarterly_summary_passes_correct_arguments(monkeypatch):

    calls = []

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_total",
        lambda year, quarter: calls.append(("total", year, quarter)) or {"summary": {}}
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_monthly_totals",
        lambda year, quarter: calls.append(("monthly", year, quarter)) or {"monthly_breakdown": {}}
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_category_total_for_summary",
        lambda year, quarter: calls.append(("categories", year, quarter)) or {"category_breakdown": {}}
    )

    monkeypatch.setattr(
        expense_service,
        "get_quarterly_largest_expense",
        lambda year, quarter: calls.append(("largest", year, quarter)) or {}
    )

    expense_service.get_quarterly_expense_summary(2026, 3)

    assert calls == [
        ("total", 2026, 3),
        ("monthly", 2026, 3),
        ("categories", 2026, 3),
        ("largest", 2026, 3)
    ]
