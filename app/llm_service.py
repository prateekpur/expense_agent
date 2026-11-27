import os
from dotenv import load_dotenv
import openai
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
model = init_chat_model("gpt-4o-mini", model_provider="openai")
# 1. Define system and user roles
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a personal expense assistant."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{query}")
])

def execute_prompt(query: str, history) :
    formatted_prompt = prompt.invoke({"query": query, "history": history})
    response = model.invoke(formatted_prompt)
    return response.content
