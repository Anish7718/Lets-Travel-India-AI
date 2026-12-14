"""
Let's Travel India AI
Consolidated SQLAlchemy Database Model Generator

Run from project root:
python backend/scripts/generate_database_models.py

Creates 11 model modules and registers 33 tables.
Does not connect to PostgreSQL or run migrations.
"""

from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "backend" / "app" / "models"


# ============================================================
# 1. USER MANAGEMENT - 3 TABLES
# ============================================================

USER = '''
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    phone_number: Mapped[str | None] = mapped_column(String(25))
    profile_image_url: Mapped[str | None] = mapped_column(String(500))
    bio: Mapped[str | None] = mapped_column(Text)

    user = relationship("User", back_populates="profile")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    preferred_language: Mapped[str] = mapped_column(String(20), default="en")
    preferred_currency: Mapped[str] = mapped_column(String(3), default="INR")
    budget_level: Mapped[str | None] = mapped_column(String(30))
    interests: Mapped[str | None] = mapped_column(Text)

    user = relationship("User", back_populates="preferences")
'''


# ============================================================
# 2. LOCATION INTELLIGENCE - 5 TABLES
# ============================================================

LOCATION = '''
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
'''


# ============================================================
# 3. TRAVEL DESTINATIONS - 3 TABLES
# ============================================================

DESTINATION = '''
from datetime import datetime, timezone
from sqlalchemy import String, Text, Boolean, DateTime, Float, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)


class DestinationCategory(Base):
    __tablename__ = "destination_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    destinations = relationship("Destination", back_populates="category")


class Destination(Base):
    __tablename__ = "destinations"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("destination_categories.id", ondelete="RESTRICT"), index=True)
    locality_id: Mapped[int | None] = mapped_column(ForeignKey("localities.id", ondelete="SET NULL"), index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    entry_fee: Mapped[float | None] = mapped_column(Numeric(10, 2))
    opening_hours: Mapped[str | None] = mapped_column(String(255))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    category = relationship("DestinationCategory", back_populates="destinations")
    images = relationship("DestinationImage", back_populates="destination", cascade="all, delete-orphan")


class DestinationImage(Base):
    __tablename__ = "destination_images"

    id: Mapped[int] = mapped_column(primary_key=True)
    destination_id: Mapped[int] = mapped_column(ForeignKey("destinations.id", ondelete="CASCADE"), index=True)
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    caption: Mapped[str | None] = mapped_column(String(255))

    destination = relationship("Destination", back_populates="images")
'''


# ============================================================
# 4. ACCOMMODATION - 3 TABLES
# ============================================================

ACCOMMODATION = '''
from sqlalchemy import String, Text, Boolean, Float, Integer, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.session import Base


class Hotel(Base):
    __tablename__ = "hotels"

    id: Mapped[int] = mapped_column(primary_key=True)
    locality_id: Mapped[int | None] = mapped_column(ForeignKey("localities.id", ondelete="SET NULL"), index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    accommodation_type: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    contact_number: Mapped[str | None] = mapped_column(String(25))
    website_url: Mapped[str | None] = mapped_column(String(500))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    rooms = relationship("HotelRoom", back_populates="hotel", cascade="all, delete-orphan")
    amenities = relationship("HotelAmenity", back_populates="hotel", cascade="all, delete-orphan")


class HotelRoom(Base):
    __tablename__ = "hotel_rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"), index=True)
    room_type: Mapped[str] = mapped_column(String(100), nullable=False)
    price_per_night: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, default=2)
    is_listed: Mapped[bool] = mapped_column(Boolean, default=True)

    hotel = relationship("Hotel", back_populates="rooms")


class HotelAmenity(Base):
    __tablename__ = "hotel_amenities"

    id: Mapped[int] = mapped_column(primary_key=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255))

    hotel = relationship("Hotel", back_populates="amenities")
'''


# ============================================================
# 5. RESTAURANTS - 2 TABLES
# ============================================================

RESTAURANT = '''
from sqlalchemy import String, Text, Boolean, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.session import Base


class RestaurantCategory(Base):
    __tablename__ = "restaurant_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    restaurants = relationship("Restaurant", back_populates="category")


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("restaurant_categories.id", ondelete="RESTRICT"), index=True)
    locality_id: Mapped[int | None] = mapped_column(ForeignKey("localities.id", ondelete="SET NULL"), index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    price_range: Mapped[str | None] = mapped_column(String(30))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    category = relationship("RestaurantCategory", back_populates="restaurants")
'''


# ============================================================
# 6. REVIEWS - 3 TABLES
# ============================================================

REVIEW = '''
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, SmallInteger, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    destination_id: Mapped[int | None] = mapped_column(ForeignKey("destinations.id", ondelete="CASCADE"))
    hotel_id: Mapped[int | None] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"))
    restaurant_id: Mapped[int | None] = mapped_column(ForeignKey("restaurants.id", ondelete="CASCADE"))
    title: Mapped[str | None] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(destination_id, hotel_id, restaurant_id) = 1",
            name="ck_review_one_target"
        ),
    )


class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(primary_key=True)
    review_id: Mapped[int] = mapped_column(ForeignKey("reviews.id", ondelete="CASCADE"), unique=True)
    score: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    __table_args__ = (
        CheckConstraint("score BETWEEN 1 AND 5", name="ck_rating_score"),
    )


class Favorite(Base):
    __tablename__ = "favorites"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    destination_id: Mapped[int | None] = mapped_column(ForeignKey("destinations.id", ondelete="CASCADE"))
    hotel_id: Mapped[int | None] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"))
    restaurant_id: Mapped[int | None] = mapped_column(ForeignKey("restaurants.id", ondelete="CASCADE"))

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(destination_id, hotel_id, restaurant_id) = 1",
            name="ck_favorite_one_target"
        ),
    )
'''


# ============================================================
# 7. TRAVEL PLANNING - 3 TABLES
# ============================================================

TRAVEL_PLAN = '''
from datetime import datetime, timezone, date
from sqlalchemy import String, Text, DateTime, Date, ForeignKey, Numeric, Integer, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)


class TravelPlan(Base):
    __tablename__ = "travel_plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    estimated_budget: Mapped[float | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    status: Mapped[str] = mapped_column(String(30), default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    days = relationship("ItineraryDay", back_populates="travel_plan", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint(
            "end_date IS NULL OR start_date IS NULL OR end_date >= start_date",
            name="ck_travel_plan_dates"
        ),
    )


class ItineraryDay(Base):
    __tablename__ = "itinerary_days"

    id: Mapped[int] = mapped_column(primary_key=True)
    travel_plan_id: Mapped[int] = mapped_column(ForeignKey("travel_plans.id", ondelete="CASCADE"), index=True)
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    day_date: Mapped[date | None] = mapped_column(Date)
    title: Mapped[str | None] = mapped_column(String(200))

    travel_plan = relationship("TravelPlan", back_populates="days")
    items = relationship("ItineraryItem", back_populates="day", cascade="all, delete-orphan")


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    itinerary_day_id: Mapped[int] = mapped_column(ForeignKey("itinerary_days.id", ondelete="CASCADE"), index=True)
    destination_id: Mapped[int | None] = mapped_column(ForeignKey("destinations.id", ondelete="SET NULL"))
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[str | None] = mapped_column(String(10))
    duration_minutes: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)

    day = relationship("ItineraryDay", back_populates="items")
'''


# ============================================================
# 8. TRANSPORTATION - 3 TABLES
# ============================================================

TRANSPORTATION = '''
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base


class TransportOption(Base):
    __tablename__ = "transport_options"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    mode: Mapped[str] = mapped_column(String(40), nullable=False)
    provider_name: Mapped[str | None] = mapped_column(String(150))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class TransportRoute(Base):
    __tablename__ = "transport_routes"

    id: Mapped[int] = mapped_column(primary_key=True)
    transport_option_id: Mapped[int] = mapped_column(ForeignKey("transport_options.id", ondelete="CASCADE"), index=True)
    origin_locality_id: Mapped[int | None] = mapped_column(ForeignKey("localities.id", ondelete="SET NULL"))
    destination_locality_id: Mapped[int | None] = mapped_column(ForeignKey("localities.id", ondelete="SET NULL"))
    route_name: Mapped[str | None] = mapped_column(String(200))
    distance_km: Mapped[float | None] = mapped_column(Numeric(10, 2))


class TransportSchedule(Base):
    __tablename__ = "transport_schedules"

    id: Mapped[int] = mapped_column(primary_key=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("transport_routes.id", ondelete="CASCADE"), index=True)
    departure_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    arrival_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    fare: Mapped[float | None] = mapped_column(Numeric(10, 2))
    source_url: Mapped[str | None] = mapped_column(String(500))
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
'''


# ============================================================
# 9. AI / MULTI-LLM - 3 TABLES
# ============================================================

AI_MODEL = '''
from datetime import datetime, timezone
from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)


class AIProvider(Base):
    __tablename__ = "ai_providers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    provider_type: Mapped[str] = mapped_column(String(40), nullable=False)
    base_url: Mapped[str | None] = mapped_column(String(500))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class AIModel(Base):
    __tablename__ = "ai_models"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("ai_providers.id", ondelete="CASCADE"), index=True)
    model_name: Mapped[str] = mapped_column(String(150), nullable=False)
    context_window: Mapped[int | None] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class LLMInteraction(Base):
    __tablename__ = "llm_interactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    model_id: Mapped[int | None] = mapped_column(ForeignKey("ai_models.id", ondelete="SET NULL"), index=True)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    response: Mapped[str | None] = mapped_column(Text)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    estimated_cost: Mapped[float | None] = mapped_column(Numeric(12, 6))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
'''


# ============================================================
# 10. RAG - 3 TABLES
# ============================================================

RAG = '''
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str | None] = mapped_column(String(1000))
    mime_type: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(30), default="uploaded")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    embedding_reference: Mapped[str | None] = mapped_column(String(500))


class RetrievalLog(Base):
    __tablename__ = "retrieval_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    document_id: Mapped[int | None] = mapped_column(ForeignKey("documents.id", ondelete="SET NULL"), index=True)
    query: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_chunk_ids: Mapped[list | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
'''


# ============================================================
# 11. SECURITY - 2 TABLES
# ============================================================

SECURITY = '''
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.session import Base

def utcnow():
    return datetime.now(timezone.utc)


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_type: Mapped[str | None] = mapped_column(String(100))
    resource_id: Mapped[str | None] = mapped_column(String(100))
    details: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
'''


# ============================================================
# CENTRAL MODEL REGISTRATION
# ============================================================

INIT_CODE = '''
from backend.app.db.session import Base

from backend.app.models.user import User, UserProfile, UserPreference
from backend.app.models.location import State, District, Tehsil, City, Locality
from backend.app.models.destination import DestinationCategory, Destination, DestinationImage
from backend.app.models.accommodation import Hotel, HotelRoom, HotelAmenity
from backend.app.models.restaurant import RestaurantCategory, Restaurant
from backend.app.models.review import Review, Rating, Favorite
from backend.app.models.travel_plan import TravelPlan, ItineraryDay, ItineraryItem
from backend.app.models.transportation import TransportOption, TransportRoute, TransportSchedule
from backend.app.models.ai_model import AIProvider, AIModel, LLMInteraction
from backend.app.models.rag import Document, DocumentChunk, RetrievalLog
from backend.app.models.security import RefreshToken, AuditLog

__all__ = [
    "Base",
    "User", "UserProfile", "UserPreference",
    "State", "District", "Tehsil", "City", "Locality",
    "DestinationCategory", "Destination", "DestinationImage",
    "Hotel", "HotelRoom", "HotelAmenity",
    "RestaurantCategory", "Restaurant",
    "Review", "Rating", "Favorite",
    "TravelPlan", "ItineraryDay", "ItineraryItem",
    "TransportOption", "TransportRoute", "TransportSchedule",
    "AIProvider", "AIModel", "LLMInteraction",
    "Document", "DocumentChunk", "RetrievalLog",
    "RefreshToken", "AuditLog",
]
'''


# ============================================================
# GENERATOR
# ============================================================

FILES = {
    "user.py": USER,
    "location.py": LOCATION,
    "destination.py": DESTINATION,
    "accommodation.py": ACCOMMODATION,
    "restaurant.py": RESTAURANT,
    "review.py": REVIEW,
    "travel_plan.py": TRAVEL_PLAN,
    "transportation.py": TRANSPORTATION,
    "ai_model.py": AI_MODEL,
    "rag.py": RAG,
    "security.py": SECURITY,
}


def main():
    MODELS.mkdir(parents=True, exist_ok=True)

    for filename, source in FILES.items():
        file_path = MODELS / filename
        file_path.write_text(dedent(source).lstrip(), encoding="utf-8")
        print(f"Created/updated: {filename}")

    init_path = MODELS / "__init__.py"
    init_path.write_text(dedent(INIT_CODE).lstrip(), encoding="utf-8")

    print("\\nDatabase model generation completed.")
    print(f"Model modules: {len(FILES)}")
    print("Expected database tables: 33")
    print("Alembic model registration: updated")
    print("PostgreSQL migration: NOT executed")


if __name__ == "__main__":
    main()