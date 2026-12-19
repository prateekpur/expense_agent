from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from app.schemas import ExpenseRequest
from app.prompts import EXPENSE_REQUEST_PROMPT
from datetime import date

load_dotenv()
model = init_chat_model("openai:gpt-4o-mini")

structured_model = model.with_structured_output(ExpenseRequest)


def parse_expense_request(user_question: str) -> ExpenseRequest:
    today = date.today()
    date_context = f"""
    Today's date is {today.isoformat()}.
    Current month is {today.month}.
    Current year is {today.year}.
    """
    messages = [
        ("system", EXPENSE_REQUEST_PROMPT + date_context),
        ("human", user_question)
    ]
    result = structured_model.invoke(messages)
    return result