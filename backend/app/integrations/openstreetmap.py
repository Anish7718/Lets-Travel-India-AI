import httpx

from typing import Any


class OpenStreetMapService:
    """
    OpenStreetMap Overpass API integration.

    Discovers nearby tourist attractions, temples,
    hotels, restaurants and natural places.
    """

    OVERPASS_URL = "https://overpass-api.de/api/interpreter"

    USER_AGENT = "LetsTravelIndiaAI/0.1"

    CATEGORY_FILTERS = {
        "tourism": [
            'node["tourism"~"attraction|museum|viewpoint|artwork"]',
            'way["tourism"~"attraction|museum|viewpoint"]',
            'relation["tourism"~"attraction|museum|viewpoint"]',
        ],
        "temples": [
            'node["amenity"="place_of_worship"]["religion"="hindu"]',
            'way["amenity"="place_of_worship"]["religion"="hindu"]',
            'relation["amenity"="place_of_worship"]["religion"="hindu"]',
        ],
        "hotels": [
            'node["tourism"~"hotel|guest_house|hostel"]',
            'way["tourism"~"hotel|guest_house|hostel"]',
            'relation["tourism"~"hotel|guest_house|hostel"]',
        ],
        "restaurants": [
            'node["amenity"="restaurant"]',
            'way["amenity"="restaurant"]',
            'relation["amenity"="restaurant"]',
        ],
        "nature": [
            'node["natural"~"peak|waterfall|beach|cave"]',
            'way["natural"~"peak|waterfall|beach|cave"]',
            'relation["natural"~"peak|waterfall|beach|cave"]',
        ],
    }

    def build_query(
        self,
        latitude: float,
        longitude: float,
        radius: int,
        category: str,
    ) -> str:

        filters = self.CATEGORY_FILTERS.get(category)

        if not filters:
            raise ValueError("Unsupported place category.")

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        if not 100 <= radius <= 50000:
            raise ValueError(
                "Radius must be between 100 and 50000 meters."
            )

        query_parts = []

        for filter_query in filters:
            query_parts.append(
                f"{filter_query}(around:{radius},{latitude},{longitude});"
            )

        query = f"""
        [out:json][timeout:25];
        (
            {"".join(query_parts)}
        );
        out center tags;
        """

        return query

    async def search_nearby_places(
        self,
        latitude: float,
        longitude: float,
        radius: int = 5000,
        category: str = "tourism",
    ) -> list[dict[str, Any]]:

        query = self.build_query(
            latitude=latitude,
            longitude=longitude,
            radius=radius,
            category=category,
        )

        headers = {
            "User-Agent": self.USER_AGENT,
            "Accept": "application/json",
        }

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(40.0, connect=10.0),
            headers=headers,
        ) as client:

            try:
                response = await client.post(
                    self.OVERPASS_URL,
                    data={"data": query},
                )

                response.raise_for_status()

            except httpx.HTTPStatusError:
                raise

            except httpx.RequestError:
                raise

            try:
                results = response.json()

            except ValueError as error:
                raise httpx.RequestError(
                    "Overpass API returned an invalid JSON response.",
                    request=response.request,
                ) from error

        if (
            not isinstance(results, dict)
            or not isinstance(results.get("elements"), list)
        ):
            raise httpx.RequestError(
                "Overpass API returned an unexpected response structure.",
                request=response.request,
            )

        places = []

        for item in results["elements"]:

            tags = item.get("tags", {})

            if not isinstance(tags, dict):
                continue

            name = tags.get("name")

            if not name:
                continue

            latitude_value = item.get("lat")
            longitude_value = item.get("lon")

            if latitude_value is None or longitude_value is None:
                center = item.get("center", {})

                latitude_value = center.get("lat")
                longitude_value = center.get("lon")

            if latitude_value is None or longitude_value is None:
                continue

            places.append({
                "osm_id": item["id"],
                "osm_type": item["type"],
                "name": name,
                "category": category,
                "latitude": float(latitude_value),
                "longitude": float(longitude_value),
                "address": tags.get("addr:full"),
                "website": tags.get("website"),
                "phone": tags.get("phone"),
                "opening_hours": tags.get("opening_hours"),
                "tags": tags,
            })

        return places


openstreetmap_service = OpenStreetMapService()