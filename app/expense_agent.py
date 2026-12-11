import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage
from app.expense_tools import get_total_expenses, get_total_expenses_by_category, get_expenses_by_date_range, list_all_expenses 
from app.expense_tools import get_largest_expense, add_expense, update_expense, delete_expense, get_monthly_expense_summary, compare_monthly_expenses
from app.database import Base, engine
from app.models import Expense
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig

Base.metadata.create_all(bind=engine)
load_dotenv()
checkpointer = InMemorySaver()
tools = [get_total_expenses, get_total_expenses_by_category, get_expenses_by_date_range, list_all_expenses, get_largest_expense, add_expense, 
         update_expense, delete_expense, get_monthly_expense_summary, compare_monthly_expenses]
agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=tools,
    system_prompt="""
    You are a personal expense management assistant.

    Help users understand their expenses.
    Use available tools to retrieve expense information.
    Never invent expense amounts or records.
    """,
    checkpointer=checkpointer
)
config: RunnableConfig = {"configurable": {"thread_id": "expense_user_1"}}
while True:
    query = input("Enter your question")
    if query.lower() in ['quit', 'exit']:
        break
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": query}
        ]
    }, config=config)
    for message in result["messages"]:
        print("\nMessage:", type(message).__name__)
        if hasattr(message, "tool_calls") and message.tool_calls:
            print("Tool calls:", message.tool_calls)
        if isinstance(message, ToolMessage):
            print("Tool result:", message.content)

    print(result["messages"][-1].content)
    #print("\nAssistant:" , result.values)
