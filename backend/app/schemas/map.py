from typing import Any

from pydantic import BaseModel, Field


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
