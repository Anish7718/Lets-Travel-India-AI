from sqlalchemy import String, Boolean, Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.session import Base


class State(Base):
    __tablename__ = "states"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    code: Mapped[str | None] = mapped_column(String(10), unique=True)

    districts = relationship("District", back_populates="state")


class District(Base):
    __tablename__ = "districts"

    id: Mapped[int] = mapped_column(primary_key=True)
    state_id: Mapped[int] = mapped_column(ForeignKey("states.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)

    state = relationship("State", back_populates="districts")
    tehsils = relationship("Tehsil", back_populates="district")

    __table_args__ = (
        UniqueConstraint("state_id", "name", name="uq_district_state_name"),
    )


class Tehsil(Base):
    __tablename__ = "tehsils"

    id: Mapped[int] = mapped_column(primary_key=True)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)

    district = relationship("District", back_populates="tehsils")
    cities = relationship("City", back_populates="tehsil")

    __table_args__ = (
        UniqueConstraint("district_id", "name", name="uq_tehsil_district_name"),
    )


class City(Base):
    __tablename__ = "cities"

    id: Mapped[int] = mapped_column(primary_key=True)
    tehsil_id: Mapped[int] = mapped_column(ForeignKey("tehsils.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)

    tehsil = relationship("Tehsil", back_populates="cities")
    localities = relationship("Locality", back_populates="city")

    __table_args__ = (
        UniqueConstraint("tehsil_id", "name", name="uq_city_tehsil_name"),
    )


class Locality(Base):
    __tablename__ = "localities"

    id: Mapped[int] = mapped_column(primary_key=True)
    city_id: Mapped[int] = mapped_column(ForeignKey("cities.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    city = relationship("City", back_populates="localities")

    __table_args__ = (
        UniqueConstraint("city_id", "name", name="uq_locality_city_name"),
    )
