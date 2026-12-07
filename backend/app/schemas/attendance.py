from datetime import date
from typing import Literal
from pydantic import BaseModel, Field


class LeaveInput(BaseModel):
    category: Literal["annual", "sick", "unpaid"]
    start_day: date
    end_day: date
    reason: str = Field(min_length=3, max_length=2000)


class LeaveDecision(BaseModel):
    status: Literal["approved", "rejected"]
    note: str = Field(default="", max_length=2000)
