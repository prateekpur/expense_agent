from app import expense_service
from app.database import Base, engine
from app.models import Expense
from datetime import date


Base.metadata.create_all(bind=engine)

def main():
    print("Begin")

if __name__ == "__main__":
    main()