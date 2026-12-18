from typing import TypedDict, Optional, Any, Literal
from app import expense_service
from langgraph.graph import StateGraph, START, END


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
    analysis_type: Literal["category", "largest_expense", "comparison", "full_report"] | None


def category_analysis_node(state: ExpenseAnalysisState):
    month = state["month"]
    year = state["year"]
    results = expense_service.get_monthly_category_totals(month, year)
    return {
        "category_totals": results or []
    }

def largest_expense_node(state: ExpenseAnalysisState):
    month = state["month"]
    year = state["year"]
    result = expense_service.get_monthly_largest_expense(month, year)
    return {
        "largest_expense": result
    }

def monthly_comparison_node(state: ExpenseAnalysisState):
    cur_month = state["month"]
    cur_year = state["year"]
    past_month = state["previous_month"]
    past_year = state["previous_year"]
    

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
        max_cat = max(category_analysis, key=lambda x: x[1])
    if max_cat:
        category_result = (
            f"Highest-spending category: {max_cat[0]} "
            f"(${max_cat[1] / 100:,.2f})"
        )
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
        report = monthly_comparison or "No comparison available."
    else:
        report = (
            f"{category_result}\n\n"
            f"{largest_expense_result}\n\n"
            f"{monthly_comparison or 'No comparison available.'}"
        )
    return {"final_report": report}

def classify_request(state: ExpenseAnalysisState):
    question = state["user_question"].lower()
    if "compare" in question:
        analysis_type = "comparison"
    elif "largest" in question:
        analysis_type = "largest_expense"
    elif "category" in question:
        analysis_type = "category"
    elif "summary" in question or "report" in question:
        analysis_type = "full_report"
    else:
        analysis_type = "full_report"
    return {"analysis_type": analysis_type}

def route_request(state: ExpenseAnalysisState):
    analysis_type = state["analysis_type"]
    if analysis_type == "category":
        return "category_analysis"
    elif analysis_type == "largest_expense":
        return "largest_expense"
    elif analysis_type == "comparison":
        return "monthly_comparison"
    elif analysis_type == "full_report":
        return [
            "category_analysis",
            "largest_expense",
            "monthly_comparison"
        ]
    return "full_report"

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
builder.add_edge(
    ["category_analysis",
     "largest_expense",
     "monthly_comparison"],
    "generate_report"
)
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
        "user_question": "Give me a complete expense report for November 2026.",
        "analysis_type": None
    }

    result = graph.invoke(initial_state)

    print(result)