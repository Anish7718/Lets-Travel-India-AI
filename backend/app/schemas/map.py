from pydantic import BaseModel, Field, ConfigDict
from typing import Any


class GeocodingResult(BaseModel):
    name: str | None = None
    display_name: str
    latitude: float
    longitude: float
    type: str | None = None
    address: dict[str, Any] = Field(default_factory=dict)


class ReverseGeocodingResult(BaseModel):
    display_name: str | None = None
    lat: str | None = None
    lon: str | None = None
    address: dict[str, Any] = Field(default_factory=dict)


class NearbyPlaceResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    osm_id: int
    osm_type: str
    name: str
    category: str
    latitude: float
    longitude: float
    address: str | dict[str, Any] | None = None
    website: str | None = None
    phone: str | None = None
    opening_hours: str | None = None
    tags: dict[str, Any] = Field(default_factory=dict)