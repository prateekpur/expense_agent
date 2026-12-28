from typing import TypedDict, Optional, Any, Literal

from pydantic import Field
from app import expense_service
from langgraph.graph import StateGraph, START, END
from app.schemas import ExpenseIntent
from app.expense_request_parser import parse_expense_request


class ExpenseAnalysisState(TypedDict):
    month: int
    year: int
    previous_month: int | None
    previous_year: int | None

    monthly_summary: Optional[Any]
    category_totals: Optional[Any]
    largest_expense: Optional[Any]
    monthly_comparison: Optional[str]
    yearly_comparison: Optional[str]
    quarterly_comparison: Optional[Any]
    quarterly_summary: Optional[Any]

    final_report: Optional[str]
    user_question: str
    analysis_type: ExpenseIntent | None
    category: str | None
    comparison_type: str | None

    current_quarter: int | None
    previous_quarter: int | None
    quarter: int | None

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

def yearly_comparison_node(state: ExpenseAnalysisState):
    cur_year = state["year"]
    prev_year = state["previous_year"]
    result = expense_service.yearly_category_comparison(cur_year, prev_year)
    return {"yearly_comparison": result}

def quarterly_comparison_node(state: ExpenseAnalysisState):
    year = state["year"]
    current_quarter = state["current_quarter"]
    previous_quarter = state["previous_quarter"]
    result = expense_service.quarterly_category_comparison(year, current_quarter, previous_quarter)

    return {"quarterly_comparison": result}

def quarterly_summary_node(state: ExpenseAnalysisState):
    year = state["year"]
    quarter = state["quarter"]
    print("Executing quarterly summary node")
    print(f"Year: {year}, Quarter: {quarter}")
    if year is None or quarter is None:
        raise ValueError("Year and quarter are required for quarterly summary")
    result = expense_service.get_quarterly_expense_summary(year, quarter)
    return {"quarterly_summary": result}

def generate_report_node(state: ExpenseAnalysisState):
    largest_expense = state["largest_expense"]
    monthly_comparison = state["monthly_comparison"]
    yearly_comparison = state["yearly_comparison"]
    quarterly_comparison = state["quarterly_comparison"]
    quarterly_summary = state.get("quarterly_summary")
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
    elif analysis_type == "summary":
        report = format_quarterly_summary(quarterly_summary)

    elif analysis_type == "comparison":
        if state["comparison_type"] == "monthly":
            if isinstance(monthly_comparison, dict):
                report = format_category_comparison(monthly_comparison, state)
            else:
                report = monthly_comparison or "No comparison available."

        elif state["comparison_type"] == "yearly":
            if yearly_comparison:
                report = format_yearly_comparison(yearly_comparison, state)
            else:
                report = "No yearly comparison available."

        elif state["comparison_type"] == "quarterly":
            if quarterly_comparison:
                report = format_quarterly_comparison(quarterly_comparison, state)
            else:
                report = "No quarterly comparison available."

        else:
            report = "Unsupported comparison type."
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
        "comparison_type": request.comparison_type,
        "category": request.category,
        "month": request.month,
        "year": request.year,
        "previous_month": request.previous_month,
        "previous_year": request.previous_year,
        "current_quarter": request.current_quarter,
        "previous_quarter": request.previous_quarter ,
        "quarter": request.quarter       
    }

def route_request(state: ExpenseAnalysisState):
    analysis_type = state["analysis_type"]
    if analysis_type == "category":
        return "category_analysis"
    elif analysis_type == "largest_expense":
        return "largest_expense"
    elif analysis_type == "comparison":
        comparison_type = state["comparison_type"]
        if comparison_type == "monthly":
            return "monthly_comparison"
        elif comparison_type == "yearly":
            return "yearly_comparison"
        elif comparison_type == "quarterly":
            return "quarterly_comparison"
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
    elif analysis_type == "summary":
        return "quarterly_summary_node"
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

def format_yearly_comparison(result, state):
    summary = result["yearly_summary"]
    categories = result["categories"]

    current_year = state["year"]
    previous_year = state["previous_year"]

    report = (
        f"Yearly Expense Comparison\n"
        f"{current_year}: ${summary[current_year] / 100:,.2f}\n"
        f"{previous_year}: ${summary[previous_year] / 100:,.2f}\n"
        f"Difference: ${summary['difference'] / 100:,.2f}\n"
        f"Change: {summary['percentage']:.2f}%\n"
        f"Trend: {summary['trend']}\n\n"
        f"Category Comparisons:\n"
    )

    for category, values in categories.items():
        current = values.get(current_year, 0)
        previous = values.get(previous_year, 0)

        percentage = values["percentage"]
        if isinstance(percentage, (int, float)):
            percentage = f"{percentage:+.2f}%"

        report += (
            f"{category}: "
            f"${previous / 100:,.2f} -> "
            f"${current / 100:,.2f} "
            f"({percentage}, {values['trend']})\n"
        )

    return report

def format_quarterly_comparison(result, state):
    summary = result["quarterly_summary"]
    categories = result["categories"]

    current_quarter = state["current_quarter"]
    previous_quarter = state["previous_quarter"]

    current_label = current_quarter
    previous_label = previous_quarter

    current_total = summary[current_label]
    previous_total = summary[previous_label]

    percentage = summary["percentage"]
    percentage_text = (
        f"{percentage:+.2f}%"
        if isinstance(percentage, (int, float))
        else str(percentage)
    )

    report = (
        f"Quarterly Expense Comparison ({summary['year']})\n"
        f"{current_label}: ${current_total / 100:,.2f}\n"
        f"{previous_label}: ${previous_total / 100:,.2f}\n"
        f"Difference: ${summary['difference'] / 100:,.2f}\n"
        f"Change: {percentage_text}\n"
        f"Trend: {summary['trend']}\n\n"
        f"Category Comparisons:\n"
    )

    for category, values in categories.items():
        current = values.get(current_quarter, 0)
        previous = values.get(previous_quarter, 0)

        percentage = values["percentage"]
        if isinstance(percentage, (int, float)):
            percentage = f"{percentage:+.2f}%"

        report += (
            f"{category}: "
            f"${previous / 100:,.2f} -> "
            f"${current / 100:,.2f} "
            f"({percentage}, {values['trend']})\n"
        )

    return report

def format_quarterly_summary(result):
    if not result:
        return "No quarterly summary available."
    summary = result["summary"]
    monthly = result["monthly_breakdown"]
    categories = result["category_breakdown"]
    largest = None
    if "largest_expense" in result:
        largest = result["largest_expense"]
    report = (
        f"Quarterly Expense Summary: "
        f"{result['quarter']} {result['year']}\n\n"
        f"Overall Summary\n"
        f"Total spending: "
        f"${summary['total_amount_cents'] / 100:,.2f}\n"
        f"Total transactions: "
        f"{summary['expense_count']}\n"
        f"Average monthly spending: "
        f"${summary['average_monthly_spending_cents'] / 100:,.2f}\n"
        f"Average expense: "
        f"${summary['average_expense_cents'] / 100:,.2f}\n\n"
        f"Monthly Breakdown\n"
    )
    for month, values in monthly.items():
        report += (
            f"{month}: "
            f"${values['total_amount_cents'] / 100:,.2f} "
            f"({values['expense_count']} transactions)\n"
        )
    report += "\nCategory Breakdown\n"
    for category, values in categories.items():
        report += (
            f"{category}: "
            f"${values['total_amount_cents'] / 100:,.2f} "
            f"({values['percentage']}%, "
            f"{values['expense_count']} transactions)\n"
        )
    if largest:
        report += (
            "\nLargest Expense\n"
            f"Amount: ${largest['amount_cents'] / 100:,.2f}\n"
            f"Category: {largest['category']}\n"
            f"Description: {largest['description']}\n"
            f"Date: {largest['expense_date']}\n"
        )
    else:
        report += "\nLargest Expense\nNo expenses recorded.\n"
    return report

# Build Graph
builder = StateGraph(ExpenseAnalysisState)
builder.add_node("classify_request", classify_request)
builder.add_node("category_analysis", category_analysis_node)
builder.add_node("largest_expense", largest_expense_node)
builder.add_node("monthly_comparison", monthly_comparison_node)
builder.add_node("yearly_comparison", yearly_comparison_node)
builder.add_node("quarterly_comparison", quarterly_comparison_node)
builder.add_node("quarterly_summary_node", quarterly_summary_node)
builder.add_node("generate_report", generate_report_node)
builder.add_conditional_edges(
    "classify_request",
    route_request,
    {
        "category_analysis": "category_analysis",
        "largest_expense": "largest_expense",
        "monthly_comparison": "monthly_comparison",
        "yearly_comparison": "yearly_comparison",
        "quarterly_comparison": "quarterly_comparison",
        "quarterly_summary_node": "quarterly_summary_node",
        "full_report": "generate_report"
    }
)
builder.add_edge(START, "classify_request")
builder.add_edge("category_analysis", "generate_report")
builder.add_edge("largest_expense", "generate_report")
builder.add_edge("monthly_comparison", "generate_report")
builder.add_edge("yearly_comparison", "generate_report")
builder.add_edge("quarterly_comparison", "generate_report")
builder.add_edge("quarterly_summary_node", "generate_report")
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
        "user_question": "Summarize Q2 2024 expenses",
        "analysis_type": None,
        "category": None,
        "comparison_type": None,
        "current_quarter": None,
        "previous_quarter": None,
        "yearly_comparison": None,
        "quarterly_comparison": None,
        "quarterly_summary": None,
        "quarter": None
    }

    result = graph.invoke(initial_state)

    print(result)