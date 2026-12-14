from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    SmallInteger,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True
    )

    destination_id: Mapped[int | None] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE")
    )

    hotel_id: Mapped[int | None] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE")
    )

    restaurant_id: Mapped[int | None] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE")
    )

    title: Mapped[str | None] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow
    )

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(destination_id, hotel_id, restaurant_id) = 1",
            name="ck_review_one_target"
        ),
    )


class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(primary_key=True)

    review_id: Mapped[int] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"),
        unique=True
    )

    score: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "score BETWEEN 1 AND 5",
            name="ck_rating_score"
        ),
    )


class Favorite(Base):
    __tablename__ = "favorites"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )

    destination_id: Mapped[int | None] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE")
    )

    hotel_id: Mapped[int | None] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE")
    )

    restaurant_id: Mapped[int | None] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE")
    )

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(destination_id, hotel_id, restaurant_id) = 1",
            name="ck_favorite_one_target"
        ),

        UniqueConstraint(
            "user_id",
            "destination_id",
            name="uq_favorite_user_destination"
        ),

        UniqueConstraint(
            "user_id",
            "hotel_id",
            name="uq_favorite_user_hotel"
        ),

        UniqueConstraint(
            "user_id",
            "restaurant_id",
            name="uq_favorite_user_restaurant"
        ),
    )