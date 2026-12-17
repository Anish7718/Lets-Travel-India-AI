import asyncio

from backend.app.integrations.geocoding import geocoding_service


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

    print("\n========== GEOCODING INTEGRATION TESTS ==========\n")

    try:
        results = await geocoding_service.search_location(
            "Golden Temple, Amritsar, India",
            limit=2,
        )

        check(
            "Forward Geocoding",
            isinstance(results, list)
            and len(results) > 0
            and "latitude" in results[0],
        )

    except Exception as error:
        check("Forward Geocoding", False, str(error))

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

    try:
        await geocoding_service.reverse_geocode(120, 74)
        check("Reject Invalid Coordinates", False)

    except ValueError:
        check("Reject Invalid Coordinates", True)

    print("\n==========================================")
    print("GEOCODING INTEGRATION TEST SUMMARY")
    print("==========================================")
    print("Passed :", passed)
    print("Failed :", failed)
    print("Total  :", passed + failed)
    print("==========================================")

    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(run_tests())
    raise SystemExit(0 if success else 1)
