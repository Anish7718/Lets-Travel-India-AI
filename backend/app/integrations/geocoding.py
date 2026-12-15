import httpx

from typing import Any


class GeocodingService:
    """
    OpenStreetMap Nominatim-based geocoding service.

    Converts location names into coordinates
    and coordinates into readable addresses.
    """

    BASE_URL = "https://nominatim.openstreetmap.org"

    def __init__(self):
        self.headers = {
            "User-Agent": "LetsTravelIndiaAI/0.1 (travel-discovery-app)"
        }

    async def search_location(
        self,
        query: str,
        limit: int = 5,
    ) -> list[dict[str, Any]]:

        if not query.strip():
            return []

        params = {
            "q": query,
            "format": "jsonv2",
            "limit": min(max(limit, 1), 10),
            "addressdetails": 1,
            "countrycodes": "in",
        }

        async with httpx.AsyncClient(
            timeout=15.0,
            headers=self.headers,
        ) as client:

            response = await client.get(
                f"{self.BASE_URL}/search",
                params=params,
            )

            response.raise_for_status()

            results = response.json()

        return [
            {
                "name": item.get("name"),
                "display_name": item.get("display_name"),
                "latitude": float(item["lat"]),
                "longitude": float(item["lon"]),
                "type": item.get("type"),
                "address": item.get("address", {}),
            }
            for item in results
        ]

    async def reverse_geocode(
        self,
        latitude: float,
        longitude: float,
    ) -> dict[str, Any]:

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        params = {
            "lat": latitude,
            "lon": longitude,
            "format": "jsonv2",
            "addressdetails": 1,
        }

        async with httpx.AsyncClient(
            timeout=15.0,
            headers=self.headers,
        ) as client:

            response = await client.get(
                f"{self.BASE_URL}/reverse",
                params=params,
            )

            response.raise_for_status()

            return response.json()


geocoding_service = GeocodingService()