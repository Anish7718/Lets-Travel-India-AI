from pydantic import BaseModel, ConfigDict, Field, model_validator


# ==========================================
# Common Configuration
# ==========================================

class LocationBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# STATE SCHEMAS
# ==========================================

class StateCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str | None = Field(default=None, max_length=10)


class StateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    code: str | None = Field(default=None, max_length=10)


class StateResponse(LocationBase):
    id: int
    name: str
    code: str | None = None


# ==========================================
# DISTRICT SCHEMAS
# ==========================================

class DistrictCreate(BaseModel):
    state_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=120)


class DistrictUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)


class DistrictResponse(LocationBase):
    id: int
    state_id: int
    name: str


# ==========================================
# TEHSIL SCHEMAS
# ==========================================

class TehsilCreate(BaseModel):
    district_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=120)


class TehsilUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)


class TehsilResponse(LocationBase):
    id: int
    district_id: int
    name: str


# ==========================================
# CITY SCHEMAS
# ==========================================

class CityCreate(BaseModel):
    tehsil_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=120)


class CityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)


class CityResponse(LocationBase):
    id: int
    tehsil_id: int
    name: str


# ==========================================
# LOCALITY SCHEMAS
# ==========================================

class LocalityCreate(BaseModel):
    city_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=150)

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @model_validator(mode="after")
    def validate_coordinates(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError(
                "Latitude and longitude must be provided together."
            )
        return self


class LocalityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_coordinates(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError(
                "Latitude and longitude must be provided together."
            )
        return self


class LocalityResponse(LocationBase):
    id: int
    city_id: int
    name: str
    latitude: float | None = None
    longitude: float | None = None
    is_active: bool