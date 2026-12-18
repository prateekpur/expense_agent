
from types import SimpleNamespace

import pytest
from app import expense_service, expense_graph


@pytest.fixture
def monthly_data():
    return {
        "category_totals": [
            ("test5", 115000, 14),
            ("groceries", 24600, 3),
            ("books", 24600, 3)
        ],
        "largest_expense": SimpleNamespace(
            amount_cents=8300,
            category="test",
            description="test1"
        ),
        "monthly_comparison": "Overall Change: +1125.00%"
    }

@pytest.fixture
def report_state(monthly_data):
    return {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": monthly_data["category_totals"],
        "largest_expense": monthly_data["largest_expense"],
        "monthly_comparison": monthly_data["monthly_comparison"],
        "final_report": None
    }

def test_generate_report_node(monthly_data):
    state: expense_graph.ExpenseAnalysisState =  {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": monthly_data["category_totals"],
        "largest_expense": monthly_data["largest_expense"],
        "monthly_comparison": monthly_data["monthly_comparison"],
        "user_question": "",
        "analysis_type": None,
        "final_report": None
    }
    result = expense_graph.generate_report_node(state)

    assert "test5" in result["final_report"]
    assert "$1,150.00" in result["final_report"]
    assert "$83.00" in result["final_report"]
    assert "+1125.00%" in result["final_report"]

def test_generate_report_empty_categories(report_state):
    report_state["category_totals"] = []
    result = expense_graph.generate_report_node(report_state)
    assert "No category expenses recorded" in result["final_report"]

def test_generate_report_without_largest_expense(report_state):
    report_state["largest_expense"] = None
    result = expense_graph.generate_report_node(report_state)
    assert "No expenses recorded." in result["final_report"]

@pytest.mark.parametrize(
    "user_question, expected",
    [
        ("Which category had the highest spending?", "category"),
        ("Show my largest expense", "largest_expense"),
        ("Compare October and November", "comparison"),
        ("Give me a complete expense report", "full_report"),
        ("Show my November summary", "full_report"),
    ],
)

def test_classify_request(user_question, expected):
    state: expense_graph.ExpenseAnalysisState = {
        "user_question": user_question,
        "analysis_type": None,
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": None,
        "largest_expense": None,
        "monthly_comparison": None,
        "final_report": None,
    }
    result = expense_graph.classify_request(state)
    assert result["analysis_type"] == expected

@pytest.mark.parametrize(
    "analysis_type, expected",
    [
        ("category", "category_analysis"),
        ("largest_expense", "largest_expense"),
        ("comparison", "monthly_comparison"),
        ("full_report", "full_report"),
    ],
)

#def test_route_request(analysis_type, expected):
#    state = {"analysis_type": analysis_type}
#    result = expense_graph.route_request(state)
#    assert result == expected

def test_route_request(analysis_type, expected):
    state = {
        "analysis_type": analysis_type
    }

    result = expense_graph.route_request(state)

    assert result == expected