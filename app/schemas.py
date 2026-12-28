from typing import Literal, Optional
from pydantic import BaseModel, Field

ExpenseIntent = Literal[
    "category",
    "largest_expense",
    "comparison",
    "full_report",
    "summary"
]


class ExpenseRequest(BaseModel):
    analysis_type: ExpenseIntent
    comparison_type: Literal["monthly", "yearly", "quarterly"] | None = None
    category: Optional[str] = None

    month: Optional[int] = Field(default=None, ge=1, le=12)
    year: Optional[int] = None

    previous_month: Optional[int] = Field(
        default=None, ge=1, le=12
    )
    previous_year: Optional[int] = None
    current_quarter: Optional[int] = Field(default=None, ge=1, le=4)
    previous_quarter: Optional[int] = Field(default=None, ge=1, le=4)
    quarter: Optional[int] = Field(default=None, ge=1, le=4)