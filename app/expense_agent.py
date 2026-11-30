import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage
from app.expense_tools import get_total_expenses, get_total_expenses_by_category, get_expenses_by_date_range, list_all_expenses, get_largest_expense
from app.database import Base, engine
from app.models import Expense

Base.metadata.create_all(bind=engine)
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
messages: list[BaseMessage] = []
while True:
    query = input("Enter your question")
    if query.lower() in ['quit', 'exit']:
        break
    messages.append(HumanMessage(content=query))
    tools = [get_total_expenses, get_total_expenses_by_category, get_expenses_by_date_range, list_all_expenses, get_largest_expense]
    llm_model = "gpt-4o-mini"
    model = init_chat_model("gpt-4o-mini", model_provider="openai").bind_tools(tools)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant with access to tools."),
        MessagesPlaceholder(variable_name="messages"),
    ])
    tools_by_name = {t.name: t for t in tools}
    chain = prompt | model

    while True:
        ai_msg = chain.invoke({"query": query,"messages": messages,})
        messages.append(ai_msg)
        print("AI content:", ai_msg.content)
        print("Tool calls:", ai_msg.tool_calls)
        if not ai_msg.tool_calls:
            print(ai_msg.content)
            break

        # Execute every tool the LLM requested in this turn
        for tool_call in ai_msg.tool_calls:
            try:
                selected_tool = tools_by_name[tool_call["name"]]
                tool_msg = selected_tool.invoke(tool_call)
                print("Calling tool:", tool_call["name"])
                print("Tool arguments:", tool_call["args"])
                print("Tool result:", tool_msg)            
            except Exception as e:
                print(f"DEBUG TOOL ERROR: {type(e).__name__}: {e}")

                tool_msg = ToolMessage(
                    content=f"Tool execution failed: {e}",
                    tool_call_id=tool_call["id"]
                )
            messages.append(tool_msg)
