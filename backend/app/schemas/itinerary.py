from datetime import date as Date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ItineraryGenerateRequest(BaseModel):
    destination: str = Field(min_length=2, max_length=200)
    starting_location: str = Field(min_length=2, max_length=200)
    duration_days: int = Field(ge=1, le=14)
    start_date: Date | None = None
    budget: float = Field(gt=0)
    travellers: int = Field(default=1, ge=1, le=20)
    travel_style: Literal["budget", "standard", "luxury"] = "standard"
    interests: list[str] = Field(default_factory=list, max_length=10)
    provider: Literal["azure", "groq"] = "azure"


class ActivityResponse(BaseModel):
    name: str
    description: str
    location: str | None = None
    start_time: str | None = None
    duration_minutes: int | None = None
    estimated_cost: float = 0


class ItineraryDayResponse(BaseModel):
    day_number: int
    date: Date | None = None
    title: str
    activities: list[ActivityResponse]


class BudgetBreakdown(BaseModel):
    accommodation: float
    food: float
    transport: float
    activities: float
    total: float
    currency: str = "INR"


class ItineraryGenerateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    plan_id: int
    title: str
    destination: str
    starting_location: str
    duration_days: int
    travellers: int
    travel_style: str
    budget: BudgetBreakdown
    days: list[ItineraryDayResponse]
    provider: str
    model: str
    disclaimer: str = "All costs are approximate estimates, not verified live prices."
