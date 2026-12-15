from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


# ==========================================
# DESTINATION CATEGORY SCHEMAS
# ==========================================

class DestinationCategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class DestinationCategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None


class DestinationCategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# DESTINATION SCHEMAS
# ==========================================

class DestinationCreate(BaseModel):
    category_id: int = Field(gt=0)
    locality_id: int | None = Field(default=None, gt=0)

    name: str = Field(min_length=2, max_length=200)
    description: str | None = None

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    entry_fee: float | None = Field(default=None, ge=0)
    opening_hours: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_coordinates(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError(
                "Latitude and longitude must be provided together."
            )
        return self


class DestinationUpdate(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    locality_id: int | None = Field(default=None, gt=0)

    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    entry_fee: float | None = Field(default=None, ge=0)
    opening_hours: str | None = Field(default=None, max_length=255)

    is_verified: bool | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_coordinates(self):
        fields = self.model_fields_set

        if ("latitude" in fields) != ("longitude" in fields):
            raise ValueError(
                "Latitude and longitude must be updated together."
            )

        return self


class DestinationResponse(BaseModel):
    id: int
    category_id: int
    locality_id: int | None = None

    name: str
    description: str | None = None

    latitude: float | None = None
    longitude: float | None = None

    entry_fee: float | None = None
    opening_hours: str | None = None

    is_verified: bool
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# DESTINATION IMAGE SCHEMAS
# ==========================================

class DestinationImageCreate(BaseModel):
    image_url: str = Field(min_length=1, max_length=500)
    caption: str | None = Field(default=None, max_length=255)


class DestinationImageResponse(BaseModel):
    id: int
    destination_id: int
    image_url: str
    caption: str | None = None

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# DESTINATION DETAIL RESPONSE
# ==========================================

class DestinationDetailResponse(DestinationResponse):
    category: DestinationCategoryResponse
    images: list[DestinationImageResponse] = Field(default_factory=list)