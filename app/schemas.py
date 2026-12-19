from typing import Literal, Optional
from pydantic import BaseModel, Field

ExpenseIntent = Literal[
    "category",
    "largest_expense",
    "comparison",
    "full_report"
]


class ExpenseRequest(BaseModel):
    analysis_type: ExpenseIntent

    category: Optional[str] = None

    month: Optional[int] = Field(default=None, ge=1, le=12)
    year: Optional[int] = None

    previous_month: Optional[int] = Field(
        default=None, ge=1, le=12
    )
    previous_year: Optional[int] = None