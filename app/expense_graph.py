from typing import TypedDict, Optional, Any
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

def category_analysis_node(state: ExpenseAnalysisState):
    month = state["month"]
    year = state["year"]
    #print("Month graph file : ", month , "  Year : ", year)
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
    max_cat = None
    if category_analysis:
        max_cat = max(category_analysis, key=lambda x: x[1])
    #print(max_cat[0])
    largest_expense = state["largest_expense"]
    if largest_expense:
        largest_expense_result = (
            f"Largest individual expense: "
            f"${largest_expense.amount_cents / 100:,.2f} | "
            f"Category: {largest_expense.category} | "
            f"Description: {largest_expense.description}"
        )
    else:
        largest_expense_result = "No expenses recorded."    
    if max_cat is not None:
        category_result = (
            f"Highest-spending category: {max_cat[0]} "
            f"(${max_cat[1] / 100:,.2f})"
        )
    else:
        category_result = "No category expenses recorded."

    res = (f"{category_result}\n     Largest Expense: {largest_expense_result}\n     {monthly_comparison or 'No comparison available.'}")

    return {"final_report": res}


# Build Graph
builder = StateGraph(ExpenseAnalysisState)

builder.add_node("category_analysis", category_analysis_node)
builder.add_node("largest_expense", largest_expense_node)
builder.add_node("monthly_comparison", monthly_comparison_node)
builder.add_node("generate_report", generate_report_node)

builder.add_edge(START, "category_analysis")
builder.add_edge(START, "largest_expense")
builder.add_edge(START, "monthly_comparison")

#builder.add_edge("category_analysis", END)
#builder.add_edge("largest_expense", END)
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
        "final_report": None
    }

    result = graph.invoke(initial_state)

    print(result)