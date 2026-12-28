
import pytest

from app import expense_graph


def create_summary_state():
    """Create a valid initial state for report generation."""

    return {
        "month": None,
        "year": 2026,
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
        "user_question": "Summarize Q4 2026 expenses",
        "analysis_type": "summary",
        "category": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "quarter": 4
    }


def sample_quarterly_summary():
    return {
        "year": 2026,
        "quarter": "Q4",
        "summary": {
            "total_amount_cents": 4599,
            "expense_count": 1,
            "average_monthly_spending_cents": 1533.0,
            "average_expense_cents": 4599.0
        },
        "monthly_breakdown": {
            "October": {
                "expense_count": 1,
                "total_amount_cents": 4599
            },
            "November": {
                "expense_count": 0,
                "total_amount_cents": 0
            },
            "December": {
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
            "expense_date": "2026-10-15"
        }
    }


def test_quarterly_summary_node_calls_service(monkeypatch):
    expected_summary = sample_quarterly_summary()
    calls = []
    def mock_get_quarterly_summary(year, quarter):
        calls.append((year, quarter))
        return expected_summary
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_quarterly_expense_summary",
        mock_get_quarterly_summary
    )
    state = create_summary_state()
    result = expense_graph.quarterly_summary_node(state)
    assert calls == [(2026, 4)]
    assert result["quarterly_summary"] == expected_summary

def test_quarterly_summary_node_missing_year():
    state = create_summary_state()
    state["year"] = None
    with pytest.raises(
        ValueError,
        match="Year and quarter are required"
    ):
        expense_graph.quarterly_summary_node(state)

def test_quarterly_summary_node_missing_quarter():
    state = create_summary_state()
    state["quarter"] = None
    with pytest.raises(
        ValueError,
        match="Year and quarter are required"
    ):
        expense_graph.quarterly_summary_node(state)

def test_generate_quarterly_report_with_expenses():
    state = create_summary_state()
    state["quarterly_summary"] = sample_quarterly_summary()
    result = expense_graph.generate_report_node(state)
    report = result["final_report"]
    assert isinstance(report, str)
    assert "Quarterly Expense Summary: Q4 2026" in report
    assert "Total spending: $45.99" in report
    assert "Total transactions: 1" in report
    assert "Average monthly spending: $15.33" in report
    assert "groceries: $45.99" in report
    assert "Amount: $45.99" in report
    assert "Walmart grocery shopping" in report


def test_generate_quarterly_report_without_expenses():
    state = create_summary_state()
    state["quarterly_summary"] = {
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
    result = expense_graph.generate_report_node(state)
    report = result["final_report"]
    assert isinstance(report, str)
    assert "Quarterly Expense Summary: Q1 2026" in report
    assert "Total spending: $0.00" in report
    assert "Total transactions: 0" in report
    assert "No expenses recorded." in report
