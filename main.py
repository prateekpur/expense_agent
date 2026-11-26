from app import expense_service
from app.database import Base, engine
from app.models import Expense
from datetime import date


Base.metadata.create_all(bind=engine)

def main():
    exp = Expense(amount_cents=8000, category="test", description="test1", expense_date=date.today());
    #expense_service.add_expense(exp);
    expense_service.list_expense();

if __name__ == "__main__":
    main()