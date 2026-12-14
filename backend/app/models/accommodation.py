from sqlalchemy import (
    String,
    Text,
    Boolean,
    Float,
    Integer,
    ForeignKey,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.session import Base


class Hotel(Base):
    __tablename__ = "hotels"

    id: Mapped[int] = mapped_column(primary_key=True)

    locality_id: Mapped[int | None] = mapped_column(
        ForeignKey("localities.id", ondelete="SET NULL"),
        index=True
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    accommodation_type: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    contact_number: Mapped[str | None] = mapped_column(String(25))
    website_url: Mapped[str | None] = mapped_column(String(500))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    rooms = relationship(
        "HotelRoom",
        back_populates="hotel",
        cascade="all, delete-orphan"
    )

    amenities = relationship(
        "HotelAmenity",
        back_populates="hotel",
        cascade="all, delete-orphan"
    )


class HotelRoom(Base):
    __tablename__ = "hotel_rooms"

    id: Mapped[int] = mapped_column(primary_key=True)

    hotel_id: Mapped[int] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"),
        index=True
    )

    room_type: Mapped[str] = mapped_column(String(100), nullable=False)
    price_per_night: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, default=2)
    is_listed: Mapped[bool] = mapped_column(Boolean, default=True)

    hotel = relationship("Hotel", back_populates="rooms")


class HotelAmenity(Base):
    __tablename__ = "hotel_amenities"

    id: Mapped[int] = mapped_column(primary_key=True)

    hotel_id: Mapped[int] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"),
        index=True
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255))

    hotel = relationship("Hotel", back_populates="amenities")

    __table_args__ = (
        UniqueConstraint(
            "hotel_id",
            "name",
            name="uq_hotel_amenity_name"
        ),
    )