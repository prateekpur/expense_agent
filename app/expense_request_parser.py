from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from app.schemas import ExpenseRequest
from app.prompts import EXPENSE_REQUEST_PROMPT
from datetime import date
import re

load_dotenv()
model = init_chat_model("openai:gpt-4o-mini")

structured_model = model.with_structured_output(ExpenseRequest)


def parse_expense_request(user_question: str) -> ExpenseRequest:
    today = date.today()
    current_quarter = (today.month - 1) // 3 + 1
    date_context = f"""
    Today's date is {today.isoformat()}.
    Current month is {today.month}.
    Current year is {today.year}.
    Current quarter is Q{current_quarter}.
    """
    messages = [
        ("system", EXPENSE_REQUEST_PROMPT + date_context),
        ("human", user_question)
    ]
    result = structured_model.invoke(messages)
    # Normalize summary dates
    if result.analysis_type == "summary":

        explicit_year = re.search(r"\b(19|20)\d{2}\b", user_question)

        if not explicit_year:
            result.year = today.year

        question = user_question.lower()

        if "previous quarter" in question or "last quarter" in question:
            if current_quarter == 1:
                result.quarter = 4
                result.year = today.year - 1
            else:
                result.quarter = current_quarter - 1
                result.year = today.year

            result.previous_quarter = None
            result.current_quarter = None

        elif "current quarter" in question:
            result.quarter = current_quarter
            result.year = today.year
            result.previous_quarter = None
            result.current_quarter = None
    return result