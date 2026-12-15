import httpx

from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.app.integrations.geocoding import geocoding_service
from backend.app.integrations.openstreetmap import openstreetmap_service

from backend.app.schemas.map import (
    GeocodingResult,
    ReverseGeocodingResult,
    NearbyPlaceResponse,
)


router = APIRouter(
    prefix="/maps",
    tags=["Maps & Nearby Discovery"],
)


def handle_external_error(error: Exception):
    if isinstance(error, httpx.HTTPStatusError):
        raise HTTPException(
            status_code=502,
            detail="External map service returned an error. Please try again later.",
        )

    if isinstance(error, httpx.TimeoutException):
        raise HTTPException(
            status_code=504,
            detail="External map service timed out.",
        )

    if isinstance(error, httpx.RequestError):
        raise HTTPException(
            status_code=503,
            detail="External map service is currently unavailable.",
        )


# 1. Forward Geocoding
@router.get(
    "/geocode",
    response_model=list[GeocodingResult],
)
async def search_location(
    query: str = Query(..., min_length=2, max_length=200),
    limit: int = Query(5, ge=1, le=10),
):
    try:
        return await geocoding_service.search_location(
            query=query,
            limit=limit,
        )

    except (httpx.HTTPStatusError, httpx.RequestError) as error:
        handle_external_error(error)


# 2. Reverse Geocoding
@router.get(
    "/reverse",
    response_model=ReverseGeocodingResult,
)
async def reverse_geocode(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
):
    try:
        result = await geocoding_service.reverse_geocode(
            latitude=latitude,
            longitude=longitude,
        )

        return {
            "display_name": result.get("display_name"),
            "lat": result.get("lat"),
            "lon": result.get("lon"),
            "address": result.get("address", {}),
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except (httpx.HTTPStatusError, httpx.RequestError) as error:
        handle_external_error(error)


# 3. Nearby Places Discovery
@router.get(
    "/nearby",
    response_model=list[NearbyPlaceResponse],
)
async def get_nearby_places(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius: int = Query(5000, ge=100, le=50000),
    category: Literal[
        "tourism",
        "temples",
        "hotels",
        "restaurants",
        "nature",
    ] = "tourism",
    limit: int = Query(20, ge=1, le=100),
):
    try:
        places = await openstreetmap_service.search_nearby_places(
            latitude=latitude,
            longitude=longitude,
            radius=radius,
            category=category,
        )

        return places[:limit]

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except (httpx.HTTPStatusError, httpx.RequestError) as error:
        handle_external_error(error)
