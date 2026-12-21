from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import database, expense_service
from app.database import Base
from app.models import Expense


@pytest.fixture
def db_session(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(database, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(expense_service, "SessionLocal", TestingSessionLocal)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def sample_expenses(db_session):
    expenses = [
        Expense(
            amount_cents=24600,
            category="groceries",
            description="November groceries",
            expense_date=date(2026, 11, 12),
        ),
        Expense(
            amount_cents=18000,
            category="books",
            description="November books",
            expense_date=date(2026, 11, 18),
        ),
        Expense(
            amount_cents=1000,
            category="list_test",
            description="inside range",
            expense_date=date(2026, 11, 24),
        ),
        Expense(
            amount_cents=2000,
            category="list_test",
            description="outside range",
            expense_date=date(2026, 11, 20),
        ),
        Expense(
            amount_cents=1000,
            category="group_test",
            description="first group expense",
            expense_date=date(2026, 11, 5),
        ),
        Expense(
            amount_cents=2000,
            category="group_test",
            description="second group expense",
            expense_date=date(2026, 11, 6),
        ),
    ]
    for expense in expenses:
        expense_service.add_expense(expense)
    return expenses
