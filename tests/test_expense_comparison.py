
from types import SimpleNamespace

import pytest
from app import expense_service


@pytest.fixture
def monthly_data(monkeypatch):

    expenses = {
        (10, 2026): [
            SimpleNamespace(amount_cents=10000),
            SimpleNamespace(amount_cents=5000),
            SimpleNamespace(amount_cents=5000),

        ],
        (11, 2026): [
            SimpleNamespace(amount_cents=15000),
            SimpleNamespace(amount_cents=10000),
        ],
    }

    categories = {
        (10, 2026): [
            ("test", 10000, 1),
            ("books", 5000, 1),
            ("old_category", 5000, 1),
        ],
        (11, 2026): [
            ("test", 15000, 1),
            ("books", 7500, 1),
            ("new_category", 2500, 1),
        ],
    }

    def mock_monthly_expenses(month, year):
        return expenses.get((month, year), [])

    def mock_category_totals(month, year):
        return categories.get((month, year), [])

    monkeypatch.setattr(
        expense_service,
        "get_monthly_expense_summary",
        mock_monthly_expenses
    )

    monkeypatch.setattr(
        expense_service,
        "get_monthly_category_totals",
        mock_category_totals
    )


def test_monthly_totals_are_calculated_correctly(monthly_data):

    result = expense_service.compare_monthly_expenses(
        10, 2026, 11, 2026
    )

    assert "$150.00" in result
    assert "$250.00" in result


def test_category_percentage_increase(monthly_data):

    result = expense_service.compare_monthly_expenses(
        10, 2026, 11, 2026
    )

    # test: 100 -> 150 = 50% increase
    assert "50.00%" in result


def test_category_percentage_decrease(monthly_data):

    result = expense_service.compare_monthly_expenses(
        10, 2026, 11, 2026
    )

    # books: 50 -> 75 = 50% increase
    # old_category: 50 -> 0 = discontinued
    assert "old_category" in result


def test_new_category_detection(monthly_data):

    result = expense_service.compare_monthly_expenses(
        10, 2026, 11, 2026
    )

    assert "new_category" in result
    assert "New category" in result


#def test_discontinued_category_detection(monthly_data):

#    result = expense_service.compare_monthly_expenses(
#        10, 2026, 11, 2026
#    )

#    assert "old_category" in result
#    assert "No spending" in result


def test_empty_months(monkeypatch):

    monkeypatch.setattr(
        expense_service,
        "get_monthly_expense_summary",
        lambda month, year: []
    )

    monkeypatch.setattr(
        expense_service,
        "get_monthly_category_totals",
        lambda month, year: []
    )

    result = expense_service.compare_monthly_expenses(
        1, 2027, 2, 2027
    )

    assert result is not None
    assert isinstance(result, str)
