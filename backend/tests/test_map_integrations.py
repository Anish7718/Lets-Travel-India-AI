import asyncio

from backend.app.integrations.geocoding import geocoding_service
from backend.app.integrations.openstreetmap import openstreetmap_service


async def run_tests():

    passed = 0
    failed = 0

    def check(name, condition, details=""):
        nonlocal passed, failed

        if condition:
            passed += 1
            print(f"[PASS] {name}")
        else:
            failed += 1
            print(f"[FAIL] {name} | {details}")

    print("\n========== MAP INTEGRATION TESTS ==========\n")

    # 1. Forward Geocoding
    try:
        results = await geocoding_service.search_location(
            "Golden Temple, Amritsar, India",
            limit=2,
        )

        check(
            "Forward Geocoding",
            len(results) > 0 and "latitude" in results[0],
        )

        if results:
            latitude = results[0]["latitude"]
            longitude = results[0]["longitude"]

            print("Found:", results[0]["display_name"])

    except Exception as error:
        latitude, longitude = 31.6200, 74.8765
        check("Forward Geocoding", False, str(error))

    # 2. Reverse Geocoding
    try:
        result = await geocoding_service.reverse_geocode(
            31.6200,
            74.8765,
        )

        check(
            "Reverse Geocoding",
            bool(result.get("display_name")),
        )

    except Exception as error:
        check("Reverse Geocoding", False, str(error))

    # 3. Invalid coordinates
    try:
        await geocoding_service.reverse_geocode(
            120,
            74,
        )

        check("Reject Invalid Coordinates", False)

    except ValueError:
        check("Reject Invalid Coordinates", True)

    # 4. Invalid OSM category
    try:
        openstreetmap_service.build_query(
            31.6200,
            74.8765,
            5000,
            "invalid_category",
        )

        check("Reject Invalid Category", False)

    except ValueError:
        check("Reject Invalid Category", True)

    # 5. Invalid radius
    try:
        openstreetmap_service.build_query(
            31.6200,
            74.8765,
            100000,
            "tourism",
        )

        check("Reject Invalid Radius", False)

    except ValueError:
        check("Reject Invalid Radius", True)

    # 6. Overpass tourism search
    try:
        places = await openstreetmap_service.search_nearby_places(
            31.6200,
            74.8765,
            radius=3000,
            category="tourism",
        )

        check(
            "Nearby Tourism Search",
            isinstance(places, list),
        )

        print("Tourism places found:", len(places))

    except Exception as error:
        check("Nearby Tourism Search", False, str(error))

    # 7. Overpass temple search
    try:
        temples = await openstreetmap_service.search_nearby_places(
            31.6200,
            74.8765,
            radius=3000,
            category="temples",
        )

        check(
            "Nearby Temple Search",
            isinstance(temples, list),
        )

        print("Temples found:", len(temples))

    except Exception as error:
        check("Nearby Temple Search", False, str(error))

    # Final Report
    print("\n" + "=" * 45)
    print("MAP INTEGRATION TEST SUMMARY")
    print("=" * 45)

    print("Passed :", passed)
    print("Failed :", failed)
    print("Total  :", passed + failed)

    print("=" * 45)


if __name__ == "__main__":
    asyncio.run(run_tests())