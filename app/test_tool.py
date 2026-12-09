from app.expense_tools import get_total_expenses, get_total_expenses_by_category, get_expenses_by_date_range

#result = get_total_expenses.invoke({})
result = get_expenses_by_date_range.invoke({"start": "November 24 2026", "end": "12-31-2026"})
print(result)
#result = get_total_expenses_by_category.invoke({"category": "test1"})
#print(result)