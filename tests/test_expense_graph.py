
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
            description="test1",
            expense_date="2026-11-26"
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
        "final_report": None,
        "analysis_type": None,
        "category": None,
        "user_question": "",
        "analysis_type": "category",
        "category": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "yearly_comparison": None,
        "quarterly_comparison": None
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
        "final_report": None,
        "category": None,
        "yearly_comparison": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "quarterly_comparison": None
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
    report_state["analysis_type"] = "largest_expense"
    result = expense_graph.generate_report_node(report_state)
    assert "No expenses recorded." in result["final_report"]

@pytest.mark.parametrize(
    "user_question, expected",
    [
        ("Which category had the highest spending?", "category"),
        ("Show my largest expense", "largest_expense"),
        ("Compare October and November", "comparison"),
        ("Give me a complete expense report", "full_report"),
        ("Show my November summary", "summary"),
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
        "category": None,
        "yearly_comparison": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "quarterly_comparison": None,
        "quarter": None,
        "quarterly_summary": None
    }
    result = expense_graph.classify_request(state)
    assert result["analysis_type"] == expected

@pytest.mark.parametrize(
    "state, expected",
    [
        (
            {"analysis_type": "category"},
            "category_analysis"
        ),
        (
            {"analysis_type": "largest_expense"},
            "largest_expense"
        ),
        (
            {
                "analysis_type": "comparison",
                "comparison_type": "monthly"
            },
            "monthly_comparison"
        ),
        (
            {
                "analysis_type": "comparison",
                "comparison_type": "yearly"
            },
            "yearly_comparison"
        ),
        (
            {
                "analysis_type": "comparison",
                "comparison_type": "quarterly"
            },
            "quarterly_comparison"
        ),
        (
            {"analysis_type": "full_report", "month": 11},
            [
                "category_analysis",
                "largest_expense",
                "monthly_comparison"
            ]
        ),
    ],
)
def test_route_request(state, expected):
    result = expense_graph.route_request(state)
    assert result == expected

def test_full_report_graph(monkeypatch):
    initial_state: expense_graph.ExpenseAnalysisState = {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": None,
        "largest_expense": None,
        "monthly_comparison": None,
        "final_report": None,
        "user_question": "Give me a complete expense report for November 2026.",
        "analysis_type": None,
        "category": None,
        "yearly_comparison": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "quarterly_comparison": None
    }

    def mock_get_monthly_category_totals(month, year):
        return [('test_m1', 115000, 14), ('test_m2', 24600, 3), ('test_m3', 24600, 3), ('test_m4', 16400, 2), 
                ('test_m5', 8300, 1), ('test_m6', 6000, 4), ('test_m7', 6000, 4)]
    def mock_get_monthly_largest_expense(month, year):
        return SimpleNamespace(amount_cents=8300, category="test", description="test1", expense_date="2026-11-26")
    def mock_compare_monthly_expenses(
        previous_month, previous_year, month, year
    ):
        return ("Month 1 Total: $164.00\n"
            "Month 2 Total: $2009.00\n"
            "Overall Change: +1125.00%"
        )

    monkeypatch.setattr( expense_graph.expense_service, "get_monthly_category_totals", mock_get_monthly_category_totals)
    monkeypatch.setattr(expense_graph.expense_service, "get_monthly_largest_expense", mock_get_monthly_largest_expense)
    monkeypatch.setattr(expense_graph.expense_service, "compare_monthly_expenses", mock_compare_monthly_expenses)

    result = expense_graph.graph.invoke(initial_state)

    assert result["analysis_type"] == "full_report"
    assert result["category_totals"] is not None
    assert result["largest_expense"] is not None
    assert result["monthly_comparison"] is not None

    report = result["final_report"]

    assert "Highest-spending category:" in report
    assert "$1,150.00" in report
    assert "$83.00" in report
    assert "Overall Change: +1125.00%" in report

@pytest.mark.parametrize(
    "question, expected_type, expected_text",
    [
        (
            "Which category had the highest spending?",
            "category",
            "Highest-spending category:"
        ),
        (
            "Show my largest expense",
            "largest_expense",
            "Largest individual expense:"
        ),
        (
            "Compare October and November",
            "comparison",
            "Overall Change:"
        ),
    ],
)
def test_individual_graph_routes(question, expected_type, expected_text):
    initial_state: expense_graph.ExpenseAnalysisState = {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": None,
        "largest_expense": None,
        "monthly_comparison": None,
        "final_report": None,
        "user_question": question,
        "analysis_type": None,
        "category": None,
        "yearly_comparison": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "quarterly_comparison": None
    }
    result = expense_graph.graph.invoke(initial_state)
    assert result["analysis_type"] == expected_type
    assert result["final_report"] is not None
    assert expected_text in result["final_report"]

def test_format_category_comparison():
    result = {
        "category": "groceries",
        "previous_total": {
            "total_amount_cents": 10000,
            "expense_count": 2
        },
        "current_total": {
            "total_amount_cents": 24600,
            "expense_count": 3
        }
    }
    state = {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026
    }
    report = expense_graph.format_category_comparison(result, state)

    assert "Category: groceries" in report
    assert "$100.00" in report
    assert "$246.00" in report
    assert "+146.00%" in report

def test_format_category_comparison_zero_previous():
    result = {
        "category": "groceries",
        "previous_total": {
            "total_amount_cents": 0,
            "expense_count": 0
        },
        "current_total": {
            "total_amount_cents": 24600,
            "expense_count": 3
        }
    }
    state = {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026
    }
    report = expense_graph.format_category_comparison(result, state)
    assert "Not applicable" in report

def _category_analysis_state(month, year, category):
    return {
        "month": month,
        "year": year,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": None,
        "largest_expense": None,
        "monthly_comparison": None,
        "yearly_comparison": None,
        "quarterly_comparison": None,
        "final_report": None,
        "user_question": "",
        "analysis_type": "category",
        "category": category,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None
    }

def test_category_analysis_named_category_monthly_total(monkeypatch):
    monthly_total = {"total_amount_cents": 24600, "expense_count": 3}
    calls = []

    def mock_get_category_monthly_total(category, month, year):
        calls.append((category, month, year))
        return monthly_total

    def fail_if_called(*args, **kwargs):
        raise AssertionError("unexpected category helper was called")

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_monthly_total",
        mock_get_category_monthly_total
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_monthly_category_totals",
        fail_if_called
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_yearly_total",
        fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(11, 2026, "groceries")
    )

    assert calls == [("groceries", 11, 2026)]
    assert result["category_totals"] == monthly_total

def test_category_analysis_unnamed_monthly_totals(monkeypatch):
    monthly_totals = [("test", 115000, 14), ("groceries", 24600, 3)]

    def mock_get_monthly_category_totals(month, year):
        assert (month, year) == (11, 2026)
        return monthly_totals

    def fail_if_called(*args, **kwargs):
        raise AssertionError("unexpected category helper was called")

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_monthly_category_totals",
        mock_get_monthly_category_totals
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_monthly_total",
        fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(11, 2026, None)
    )

    assert result["category_totals"] == monthly_totals

def _fail_if_called(*args, **kwargs):
    raise AssertionError("unexpected category helper was called")

def test_category_analysis_named_category_yearly_total(monkeypatch):
    yearly_total = {"total_amount_cents": 36600, "expense_count": 5}
    calls = []

    def mock_get_category_yearly_total(category, year):
        calls.append((category, year))
        return yearly_total

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_yearly_total",
        mock_get_category_yearly_total
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_yearly_category_totals",
        _fail_if_called
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_monthly_total",
        _fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(None, 2026, "groceries")
    )

    assert calls == [("groceries", 2026)]
    assert result["category_totals"] == yearly_total

def test_category_analysis_unnamed_yearly_totals(monkeypatch):
    yearly_totals = [("books", 18000, 1), ("groceries", 24600, 3)]
    calls = []

    def mock_get_yearly_category_totals(year):
        calls.append(year)
        return yearly_totals

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_yearly_category_totals",
        mock_get_yearly_category_totals
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_yearly_total",
        _fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(None, 2026, None)
    )

    assert calls == [2026]
    assert result["category_totals"] == yearly_totals

def test_category_analysis_named_category_alltime_total(monkeypatch):
    alltime_total = {"total_amount_cents": 36600, "expense_count": 5}
    calls = []

    def mock_get_category_alltime_total(category):
        calls.append(category)
        return alltime_total

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_alltime_total",
        mock_get_category_alltime_total
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_monthly_total",
        _fail_if_called
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_yearly_total",
        _fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(None, None, "groceries")
    )

    assert calls == ["groceries"]
    assert result["category_totals"] == alltime_total

def test_category_analysis_unnamed_no_date_uses_alltime_category_totals(monkeypatch):
    alltime_totals = [("books", 18000, 1), ("groceries", 24600, 3)]

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_alltime_category_totals",
        lambda: alltime_totals
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_alltime_total",
        _fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(None, None, None)
    )

    assert result["category_totals"] == alltime_totals

def test_category_analysis_unnamed_month_without_year_totals(monkeypatch):
    alltime_totals = [("books", 18000, 1), ("groceries", 24600, 3)]

    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_alltime_category_totals",
        lambda: alltime_totals
    )
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_category_alltime_total",
        _fail_if_called
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(11, None, None)
    )

    assert result["category_totals"] == alltime_totals

def test_category_analysis_empty_results_become_list(monkeypatch):
    monkeypatch.setattr(
        expense_graph.expense_service,
        "get_monthly_category_totals",
        lambda month, year: []
    )

    result = expense_graph.category_analysis_node(
        _category_analysis_state(11, 2026, None)
    )

    assert result["category_totals"] == []

def test_generate_report_named_category_monthly_total():
    state = _category_analysis_state(11, 2026, "groceries")
    state["category_totals"] = {"total_amount_cents": 24600, "expense_count": 3}

    result = expense_graph.generate_report_node(state)

    assert "Total spending for groceries:" in result["final_report"]
    assert "$246.00" in result["final_report"]