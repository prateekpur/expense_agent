from app.database import Base, engine
from app.llm_service import execute_prompt
from langchain_core.messages import HumanMessage, AIMessage

Base.metadata.create_all(bind=engine)

def main():
    history = []    
    while True:
        query = input("Enter your question")
        if query.lower().strip() in ["quit", "exit"]:
            print("End")
            break
        answer = execute_prompt(query, history)

        history.append(HumanMessage(content=query))
        history.append(AIMessage(content=answer))
        print("\nExpense Agent:")
        print(answer)


if __name__ == "__main__":
    main()