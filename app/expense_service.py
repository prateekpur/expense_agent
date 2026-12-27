from datetime import date
from sqlalchemy import engine, func, select
from app.models import Expense
from app.database import SessionLocal

def add_expense(expense: Expense):
    #print(f"Add method : " , expense)
    execute_add_query(exp=expense);

def list_expense() -> list[Expense]:
    return execute_read_query_alchemy()

def execute_add_query(exp: Expense):
    with SessionLocal() as session:
        session.add(exp)
        session.commit()

def execute_update_query(exp: Expense):
    with SessionLocal() as session:
        updated_exp = session.get(Expense, exp.id)
        if updated_exp:
            updated_exp.description = exp.description
            updated_exp.category = exp.category
            updated_exp.amount_cents = exp.amount_cents
            updated_exp.expense_date = exp.expense_date
            session.commit()
            return True

def execute_delete_query(exp_id: int):
    with SessionLocal() as session:
        updated_exp = session.get(Expense, exp_id)
        if updated_exp:
            session.delete(updated_exp)
            session.commit()
            return True

def execute_read_query_alchemy() -> list[Expense]:
    with SessionLocal() as session:
        stmt = select(Expense)
        all_expenses = session.scalars(stmt).all()
        expenses = []
        for exp in all_expenses:
            #print("All expenses:", exp)
            expenses.append(exp)
        return expenses

def get_single_expense(id: int) -> Expense | None : 
    with SessionLocal() as session:
        expense = session.get(Expense, id)
        return expense

def get_expenses_for_category(category: str) -> list[Expense]:
    with SessionLocal() as session:
        stmt = select(Expense).where(Expense.category == category)
        all_expenses = session.scalars(stmt).all()
        expenses = []
        for exp in all_expenses:
            expenses.append(exp)
        return expenses

def get_expenses_in_date_range(startD: date, endD: date) -> list[Expense]:
    with SessionLocal() as session:
        stmt = select(Expense).where(Expense.expense_date >= startD).where(Expense.expense_date <= endD)
        all_expenses = session.scalars(stmt).all()
        expenses = []
        for exp in all_expenses:
            expenses.append(exp)
        return expenses

def get_total_expenses() -> int:
    with SessionLocal() as session:
        stmt = select(func.sum(Expense.amount_cents))
        total = session.scalar(stmt)
        return total or 0

def group_by_category():
    with SessionLocal() as session:
        stmt = (select (Expense.category, func.sum(Expense.amount_cents).label("Total")).group_by(Expense.category))
        results = session.execute(stmt).all()
        return results    

def get_largest_expense():
    with SessionLocal() as session:
        expense = (
            session.query(Expense)
            .order_by(Expense.amount_cents.desc())
            .first()
        )
        return expense

def get_monthly_largest_expense(month: int, year: int):
    startD = date(year, month, 1)
    if month == 12:
        endD = date(year + 1, 1, 1)
    else:
        endD = date(year, month + 1, 1)
    with SessionLocal() as session:
        expense = (
            session.query(Expense)
            .order_by(Expense.amount_cents.desc())
            .where(Expense.expense_date >= startD).where(Expense.expense_date < endD)
            .first()
        )
        return expense


def get_monthly_expense_summary(month: int, year: int):
    startD = date(year, month, 1)
    if month == 12:
        endD = date(year + 1, 1, 1)
    else:
        endD = date(year, month + 1, 1)

    with SessionLocal() as session:
        stmt = select(Expense).where(Expense.expense_date >= startD).where(Expense.expense_date < endD)
        return session.scalars(stmt).all()

def get_monthly_category_totals(month: int, year: int):
    #print("Month get_monthly_category_totals : ", month, " : Year : ", year)
    startD = date(year, month, 1)
    if month == 12:
        endD = date(year + 1, 1, 1)
    else:
        endD = date(year, month + 1, 1)
    with SessionLocal() as session:
        stmt = (
            select(
                Expense.category,
                func.sum(Expense.amount_cents).label("total"),
                func.count(Expense.id).label("count")
            )
            .where(Expense.expense_date >= startD)
            .where(Expense.expense_date < endD)
            .group_by(Expense.category)
            .order_by(func.sum(Expense.amount_cents).desc())
        )
        return session.execute(stmt).all()

def compare_monthly_expenses(month1: int, year1: int, month2: int, year2: int) -> str :
    month1_cat = get_monthly_category_totals(month1, year1)
    month2_cat = get_monthly_category_totals(month2, year2)
    month1_dict = {
        category: amount
        for category, amount, count in month1_cat
    }

    month2_dict = {
        category: amount
        for category, amount, count in month2_cat
    }

    all_categories = set(month1_dict) | set(month2_dict)
    #print(all_categories)
    total_mth1 = 0.0
    total_mth2 = 0.0
    for category_name, amount, num_records in month1_cat:
        total_mth1 = total_mth1 + amount
    for category_name, amount, num_records in month2_cat:
        total_mth2 = total_mth2 + amount
    category_comparisons = []
    for category_name in all_categories:
        old_amt = month1_dict.get(category_name, 0)
        new_amt = month2_dict.get(category_name, 0)
        if old_amt == 0 and new_amt > 0:
            category_comparisons.append(
            f"{category_name}: New category "
            f"(${new_amt / 100:.2f})"
        )
        elif old_amt > 0 and new_amt == 0:
            category_comparisons.append(
                f"{category_name}: No spending in Month 2 "
                f"(previously ${old_amt / 100:.2f})"
            )
        elif old_amt > 0 and new_amt > 0:
            percentage = (((new_amt - old_amt) / old_amt) * 100)
            category_comparisons.append(f"{category_name}: " f"${old_amt / 100:.2f} -> " f"${new_amt / 100:.2f} " f"({percentage:+.2f}%)")
        else:
            category_comparisons.append(f"{category_name}: " f"${old_amt / 100:.2f} -> " f"${new_amt / 100:.2f} (0.00%)")

    overall_change = (
        ((total_mth2 - total_mth1) / total_mth1) * 100
        if total_mth1 > 0 else None
    )
    overall_text = (
        f"Overall Change: {overall_change:+.2f}%"
        if overall_change is not None
        else "Overall Change: Not available (Month 1 has no spending)"
    )

    return (
        f"Month 1 Total: ${total_mth1 / 100:.2f}\n"
        f"Month 2 Total: ${total_mth2 / 100:.2f}\n"
        f"{overall_text}\n\n"
        "Category Comparisons:\n"
        + "\n".join(category_comparisons)
    )

def compare_monthly_category_expenses(category: str, previous_month: int, previous_year: int, month: int, year: int):
    previous_total = get_category_monthly_total(
        category, previous_month, previous_year
    )

    current_total = get_category_monthly_total(
        category, month, year
    )

    return {
        "category": category,
        "previous_total": previous_total,
        "current_total": current_total
    }

def get_category_monthly_total(category: str, month: int, year: int):
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)
    with SessionLocal() as session:
        stmt = (
            select(func.sum(Expense.amount_cents),func.count(Expense.id))
            .where(
                Expense.category == category,
                Expense.expense_date >= start_date,
                Expense.expense_date < end_date
            )
        )
        result = None
        total_cents, count = session.execute(stmt).one()

        return {"total_amount_cents": total_cents or 0,"expense_count": count}

def get_category_alltime_total(category: str):
    with SessionLocal() as session:
        stmt = (
            select(func.sum(Expense.amount_cents),func.count(Expense.id))
            .where(Expense.category == category)
        )
        total_cents, count = session.execute(stmt).one()

        return {"total_amount_cents": total_cents or 0,"expense_count": count}

def get_category_yearly_total(category: str, year: int):
    start_date = date(year, 1, 1)
    end_date = date(year + 1, 1, 1)
    with SessionLocal() as session:
        stmt = (
            select(func.sum(Expense.amount_cents),func.count(Expense.id))
            .where(Expense.category == category,
                   Expense.expense_date >= start_date,
                   Expense.expense_date < end_date)
        )
        total_cents, count = session.execute(stmt).one()
        return {"total_amount_cents": total_cents or 0,"expense_count": count}


def get_yearly_expense_summary(year: int):
    start_date = date(year, 1, 1)
    end_date = date(year + 1, 1, 1)
    with SessionLocal() as session:
        stmt = (
            select(func.sum(Expense.amount_cents),func.count(Expense.id))
            .where(Expense.expense_date >= start_date,
                   Expense.expense_date < end_date)
        )
        total_cents, count = session.execute(stmt).one()
        return {"total_amount_cents": total_cents or 0,"expense_count": count}

def get_alltime_category_totals():
    with SessionLocal() as session:
        stmt = (
            select(
                Expense.category,
                func.sum(Expense.amount_cents).label("total_amount_cents"),
                func.count(Expense.id).label("expense_count")
            )
            .group_by(Expense.category)
        )
        return session.execute(stmt).all()

def get_yearly_category_totals(year: int):
    start_date = date(year, 1, 1)
    end_date = date(year + 1, 1, 1)
    with SessionLocal() as session:
        stmt = (
            select(Expense.category, func.sum(Expense.amount_cents).label("total_amount_cents"),
                func.count(Expense.id).label("expense_count"))
            .where(Expense.expense_date >= start_date,
                   Expense.expense_date < end_date)
            .group_by(Expense.category)
        )
        return session.execute(stmt).all()

def get_quarterly_category_totals(year: int, quarter: int):
    start_date = date(year, 1, 1)
    if quarter == 1 :
        start_date = date(year, 1, 1)
        end_date = date(year, 4, 1)
    elif quarter == 2 :
        start_date = date(year, 4, 1)
        end_date = date(year, 7, 1)
    elif quarter == 3 :
        start_date = date(year, 7, 1)
        end_date = date(year, 10, 1)
    elif quarter == 4 :
        start_date = date(year, 10, 1)
        end_date = date(year + 1, 1, 1)
    else:
        print("Invalid quarter")
        return
    with SessionLocal() as session:
        stmt = (
            select(Expense.category, func.sum(Expense.amount_cents).label("total_amount_cents"),
                func.count(Expense.id).label("expense_count"))
            .where(Expense.expense_date >= start_date,
                   Expense.expense_date < end_date)
            .group_by(Expense.category)
        )
        return session.execute(stmt).all()

def get_yearly_largest_expense(year: int):
    start_date = date(year, 1, 1)
    end_date = date(year + 1, 1, 1)
    with SessionLocal() as session:
        expense = (
            session.query(Expense)
            .order_by(Expense.amount_cents.desc())
            .where(Expense.expense_date >= start_date).where(Expense.expense_date < end_date)
            .first()
        )
        return expense

def yearly_category_comparison(cur_year: int, prev_year: int):
    categories1 = get_yearly_category_totals(cur_year)
    categories2 = get_yearly_category_totals(prev_year)
    current = {
        "categories": {cat[0]: cat[1] for cat in categories1},
        "total_spending": sum(cat[1] for cat in categories1)
    }    
    previous = {
        "categories": {cat[0]: cat[1] for cat in categories2},
        "total_spending": sum(cat[1] for cat in categories2)
    }    
    all_categories = set(current["categories"]) | set(previous["categories"])
    result = {}
    for cat in all_categories:
        current_total = current["categories"].get(cat, 0)
        previous_total = previous["categories"].get(cat, 0)
        percentage = None
        if previous_total != 0:
            percentage = (current_total - previous_total) * 100 / previous_total
        if percentage is None:
            trend = "New expense category"
            percentage = "N/A (new category)"
        elif percentage == 0:
            trend = "No change"
        elif percentage > 0:
            trend = "Increased"
        else:
            trend = "Decreased"
        result[cat] = {
            cur_year: current_total,
            prev_year: previous_total,
            "difference": current_total - previous_total,
            "percentage": percentage,
            "trend": trend
        }
    sorted_expenses = dict(sorted(result.items(), key=lambda item: item[1][cur_year], reverse=True))
    print("Total Expenses : first : " , current["total_spending"] , " Previous : ", previous["total_spending"])
    yearly_summary = dict()
    yearly_summary[cur_year] = current["total_spending"]
    yearly_summary[prev_year] = previous["total_spending"]
    yearly_summary["difference"] = current["total_spending"] - previous["total_spending"]
    percentage = None
    if previous["total_spending"] != 0 :
        percentage = (current["total_spending"] - previous["total_spending"]) * 100 / previous["total_spending"]
    yearly_summary["percentage"] = percentage
    trend = None
    if percentage is None:
        trend = "N/A no expenses in previous year"
    elif percentage == 0:
        trend = "No change"
    elif percentage < 0:
        trend = "Decrease"
    else:
        trend = "Increase"
    yearly_summary["trend"] = trend
    result = {}
    result["yearly_summary"] = yearly_summary
    result["categories"] = sorted_expenses
    return result

def quarterly_category_comparison(cur_year: int, quarter1: int, quarter2: int):
    categories1 = get_quarterly_category_totals(cur_year, quarter1)
    #print(categories1)
    categories2 = get_quarterly_category_totals(cur_year, quarter2)
    #print("Second category \n")
    #print(categories2)
    current = {
        "categories": {cat[0]: cat[1] for cat in categories1},
        "total_spending": sum(cat[1] for cat in categories1)
    }    
    previous = {
        "categories": {cat[0]: cat[1] for cat in categories2},
        "total_spending": sum(cat[1] for cat in categories2)
    }    
    all_categories = set(current["categories"]) | set(previous["categories"])
    result = {}
    for cat in all_categories:
        current_total = current["categories"].get(cat, 0)
        previous_total = previous["categories"].get(cat, 0)
        percentage = None
        if previous_total != 0:
            percentage = (current_total - previous_total) * 100 / previous_total
        if percentage is None:
            trend = "New expense category"
            percentage = "N/A (new category)"
        elif percentage == 0:
            trend = "No change"
        elif percentage > 0:
            trend = "Increased"
        else:
            trend = "Decreased"
        result[cat] = {
            quarter1: current_total,
            quarter2: previous_total,
            "difference": current_total - previous_total,
            "percentage": percentage,
            "trend": trend
        }
    #print("Result : ", result)
    sorted_expenses = dict(sorted(result.items(), key=lambda item: item[1][quarter1], reverse=True))
    current_quarter_name = "Q" + str(quarter1)
    prev_quarter_name = "Q" + str(quarter2)
    yearly_summary = dict()
    yearly_summary["year"] = cur_year
    yearly_summary["current_quarter"] = current_quarter_name
    yearly_summary["previous_quarter"] = prev_quarter_name
    yearly_summary[quarter1] = current["total_spending"]
    yearly_summary[quarter2] = previous["total_spending"]
    yearly_summary["difference"] = current["total_spending"] - previous["total_spending"]
    percentage = None
    if previous["total_spending"] != 0 :
        percentage = (current["total_spending"] - previous["total_spending"]) * 100 / previous["total_spending"]
    yearly_summary["percentage"] = percentage
    trend = None
    if percentage is None:
        trend = "N/A no expenses in previous quarter"
    elif percentage == 0:
        trend = "No change"
    elif percentage < 0:
        trend = "Decrease"
    else:
        trend = "Increase"
    yearly_summary["trend"] = trend
    result = {}
    result["quarterly_summary"] = yearly_summary
    result["categories"] = sorted_expenses
    return result