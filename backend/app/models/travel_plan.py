from datetime import datetime, timezone, date

from sqlalchemy import (
    String,
    Text,
    DateTime,
    Date,
    ForeignKey,
    Numeric,
    Integer,
    CheckConstraint,
    UniqueConstraint,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class TravelPlan(Base):
    __tablename__ = "travel_plans"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)

    destination: Mapped[str | None] = mapped_column(String(200))
    starting_location: Mapped[str | None] = mapped_column(String(200))
    travellers: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default="1"
    )
    travel_style: Mapped[str | None] = mapped_column(String(50))
    interests: Mapped[list | None] = mapped_column(JSON)

    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    estimated_budget: Mapped[float | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    status: Mapped[str] = mapped_column(String(30), default="draft")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow
    )

    days = relationship(
        "ItineraryDay",
        back_populates="travel_plan",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(
            "end_date IS NULL OR start_date IS NULL OR end_date >= start_date",
            name="ck_travel_plan_dates"
        ),
    )


class ItineraryDay(Base):
    __tablename__ = "itinerary_days"

    id: Mapped[int] = mapped_column(primary_key=True)

    travel_plan_id: Mapped[int] = mapped_column(
        ForeignKey("travel_plans.id", ondelete="CASCADE"),
        index=True
    )

    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    day_date: Mapped[date | None] = mapped_column(Date)
    title: Mapped[str | None] = mapped_column(String(200))

    travel_plan = relationship("TravelPlan", back_populates="days")

    items = relationship(
        "ItineraryItem",
        back_populates="day",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint(
            "travel_plan_id",
            "day_number",
            name="uq_itinerary_plan_day"
        ),
        CheckConstraint(
            "day_number >= 1",
            name="ck_itinerary_day_number"
        ),
    )


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    itinerary_day_id: Mapped[int] = mapped_column(
        ForeignKey("itinerary_days.id", ondelete="CASCADE"),
        index=True
    )

    destination_id: Mapped[int | None] = mapped_column(
        ForeignKey("destinations.id", ondelete="SET NULL")
    )

    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[str | None] = mapped_column(String(10))
    duration_minutes: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)

    day = relationship("ItineraryDay", back_populates="items")

    __table_args__ = (
        UniqueConstraint(
            "itinerary_day_id",
            "sequence_number",
            name="uq_itinerary_item_sequence"
        ),
        CheckConstraint(
            "sequence_number >= 1",
            name="ck_itinerary_sequence_number"
        ),
        CheckConstraint(
            "duration_minutes IS NULL OR duration_minutes > 0",
            name="ck_itinerary_duration"
        ),
    )