from typing import TypedDict, Optional, Any, Literal
from app import expense_service
from langgraph.graph import StateGraph, START, END
from app.schemas import ExpenseIntent
from app.expense_request_parser import parse_expense_request


class ExpenseAnalysisState(TypedDict):
    month: int
    year: int
    previous_month: int
    previous_year: int

    monthly_summary: Optional[Any]
    category_totals: Optional[Any]
    largest_expense: Optional[Any]
    monthly_comparison: Optional[str]

    final_report: Optional[str]
    user_question: str
    analysis_type: ExpenseIntent | None
    category: str | None


def category_analysis_node(state: ExpenseAnalysisState):
    month = state["month"]
    year = state["year"]
    category = state["category"]
    if month is None and year is None:
        if category is not None:
            results = expense_service.get_category_alltime_total(category)
        else:
            results = expense_service.get_alltime_category_totals()
    elif month is not None and year is not None:
        if category is not None:
            results = expense_service.get_category_monthly_total(category, month, year)
        else:
            results = expense_service.get_monthly_category_totals(month, year)
    elif month is None and year is not None:
        if category is not None:
            results = expense_service.get_category_yearly_total(category, year)
        else:
            results = expense_service.get_yearly_category_totals(year)
    else:
        if category is not None:
            results = expense_service.get_category_alltime_total(category)
        else:
            results = expense_service.get_alltime_category_totals()
    return {
        "category_totals": results or []
    }

def largest_expense_node(state: ExpenseAnalysisState):
    month = state["month"]
    year = state["year"]
    if month is not None and year is not None:
        result = expense_service.get_monthly_largest_expense(month, year)
    elif month is None and year is not None:
        result = expense_service.get_yearly_largest_expense(year)
    else:
        result = expense_service.get_largest_expense()
    return {"largest_expense": result}

def monthly_comparison_node(state: ExpenseAnalysisState):
    cur_month = state["month"]
    cur_year = state["year"]
    past_month = state["previous_month"]
    past_year = state["previous_year"]
    print("State : ", state)
    
    if state["category"]:
        result = expense_service.compare_monthly_category_expenses(state["category"], past_month, past_year, cur_month, cur_year)
    else:
        result = expense_service.compare_monthly_expenses(past_month, past_year, cur_month, cur_year)
    return {"monthly_comparison": result}


def generate_report_node(state: ExpenseAnalysisState):
    largest_expense = state["largest_expense"]
    monthly_comparison = state["monthly_comparison"]
    category_analysis = state["category_totals"]
    analysis_type = state["analysis_type"]
    # Category formatting
    max_cat = None
    if category_analysis:
        if isinstance(category_analysis, dict) and state["category"]:
            category = state["category"]
            total = category_analysis["total_amount_cents"]

            category_result = (
                f"Total spending for {category}: "
                f"${total / 100:,.2f}"
            )
        elif category_analysis:
            max_cat = max(category_analysis, key=lambda x: x[1])

            category_result = (
                f"Highest-spending category: {max_cat[0]} "
                f"(${max_cat[1] / 100:,.2f})"
            )
        else:
            category_result = "No category expenses recorded."
    else:
        category_result = "No category expenses recorded."

    # Largest expense formatting
    if largest_expense:
        largest_expense_result = (
            f"Largest individual expense: "
            f"${largest_expense.amount_cents / 100:,.2f}\n"
            f"Category: {largest_expense.category}\n"
            f"Description: {largest_expense.description}\n"
            f"Date: {largest_expense.expense_date}"
        )
    else:
        largest_expense_result = "No expenses recorded."

    # Select report based on intent
    if analysis_type == "largest_expense":
        report = largest_expense_result
    elif analysis_type == "category":
        report = category_result
    elif analysis_type == "comparison":
        if isinstance(monthly_comparison, dict):
            report = format_category_comparison(
                monthly_comparison, state
            )
        else:
            report = monthly_comparison or "No comparison available."
    else:
        report = (
            f"{category_result}\n\n"
            f"{largest_expense_result}\n\n"
            f"{monthly_comparison or 'No comparison available.'}"
        )
    return {"final_report": report}

def classify_request(state: ExpenseAnalysisState):
    request = parse_expense_request(state["user_question"])
    return {
        "analysis_type": request.analysis_type,
        "category": request.category,
        "month": request.month,
        "year": request.year,
        "previous_month": request.previous_month,
        "previous_year": request.previous_year
    }

def route_request(state: ExpenseAnalysisState):
    analysis_type = state["analysis_type"]
    if analysis_type == "category":
        return "category_analysis"
    elif analysis_type == "largest_expense":
        return "largest_expense"
    elif analysis_type == "comparison":
        return "monthly_comparison"
    elif analysis_type == "full_report":
        if state["month"] is not None:
            return [
                "category_analysis",
                "largest_expense",
                "monthly_comparison"
            ]

        return [
            "category_analysis",
            "largest_expense"
        ]
    return "full_report"

def format_category_comparison(result, state):

    previous = result["previous_total"]
    current = result["current_total"]

    previous_amount = previous["total_amount_cents"] / 100
    current_amount = current["total_amount_cents"] / 100

    if previous_amount == 0:
        percentage_change = "Not applicable (no previous spending)"
    else:
        change = (
            (current_amount - previous_amount)
            / previous_amount
        ) * 100

        percentage_change = f"{change:+.2f}%"

    return (
        f"Category: {result['category']}\n\n"
        f"Previous month: ${previous_amount:,.2f} "
        f"({previous['expense_count']} transactions)\n"
        f"Current month: ${current_amount:,.2f} "
        f"({current['expense_count']} transactions)\n"
        f"Percentage change: {percentage_change}"
    )

# Build Graph
builder = StateGraph(ExpenseAnalysisState)
builder.add_node("classify_request", classify_request)
builder.add_node("category_analysis", category_analysis_node)
builder.add_node("largest_expense", largest_expense_node)
builder.add_node("monthly_comparison", monthly_comparison_node)
builder.add_node("generate_report", generate_report_node)
builder.add_conditional_edges(
    "classify_request",
    route_request
)
builder.add_edge(START, "classify_request")
builder.add_edge("category_analysis", "generate_report")
builder.add_edge("largest_expense", "generate_report")
builder.add_edge("monthly_comparison", "generate_report")

builder.add_edge("generate_report", END)
graph = builder.compile()


# Execute Graph
if __name__ == "__main__":

    initial_state: ExpenseAnalysisState = {
        "month": 11,
        "year": 2026,
        "previous_month": 10,
        "previous_year": 2026,
        "monthly_summary": None,
        "category_totals": None,
        "largest_expense": None,
        "monthly_comparison": None,
        "final_report": None,
        "user_question": "My expenses this year?",
        "analysis_type": None,
        "category": None
    }

    result = graph.invoke(initial_state)

    print(result)