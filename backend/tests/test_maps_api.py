import requests

BASE_URL = "http://127.0.0.1:8000"

passed = 0
failed = 0
warnings = 0


def check(name, url, expected_status=200, external=False):
    global passed, failed, warnings

    try:
        response = requests.get(url, timeout=45)

        if response.status_code == expected_status:
            print(f"[PASS] {name}")
            passed += 1
            return response.json() if response.content else None

        if external and response.status_code in (502, 503, 504):
            print(f"[WARN] {name}: External service unavailable ({response.status_code})")
            warnings += 1
            return None

        print(f"[FAIL] {name}: HTTP {response.status_code}")
        print(response.text[:300])
        failed += 1

    except requests.RequestException as error:
        if external:
            print(f"[WARN] {name}: External request failed: {error}")
            warnings += 1
        else:
            print(f"[FAIL] {name}: {error}")
            failed += 1

    return None


print("\n========== MAPS API TESTS ==========\n")

openapi = check(
    "OpenAPI Documentation",
    f"{BASE_URL}/openapi.json"
)

if openapi:
    paths = openapi.get("paths", {})

    for route in ["/api/v1/maps/geocode", "/api/v1/maps/reverse"]:
        if route in paths:
            print(f"[PASS] Route Registered: {route}")
            passed += 1
        else:
            print(f"[FAIL] Route Missing: {route}")
            failed += 1

    if "/api/v1/maps/nearby" not in paths:
        print("[PASS] Nearby Route Removed")
        passed += 1
    else:
        print("[FAIL] Nearby Route Still Registered")
        failed += 1

geocode = check(
    "Forward Geocoding",
    f"{BASE_URL}/api/v1/maps/geocode?query=Golden%20Temple%20Amritsar&limit=2",
    external=True
)

if geocode is not None:
    if isinstance(geocode, list) and all(
        isinstance(item, dict)
        and all(key in item for key in ("latitude", "longitude", "display_name"))
        for item in geocode
    ):
        print("[PASS] Geocoding Response Structure")
        passed += 1
    else:
        print("[FAIL] Geocoding Response Structure")
        failed += 1

reverse = check(
    "Reverse Geocoding",
    f"{BASE_URL}/api/v1/maps/reverse?latitude=31.6200&longitude=74.8765",
    external=True
)

if reverse is not None:
    if isinstance(reverse, dict) and "address" in reverse:
        print("[PASS] Reverse Response Structure")
        passed += 1
    else:
        print("[FAIL] Reverse Response Structure")
        failed += 1

check(
    "Reject Invalid Latitude",
    f"{BASE_URL}/api/v1/maps/reverse?latitude=100&longitude=74.8765",
    expected_status=422
)

check(
    "Reject Invalid Longitude",
    f"{BASE_URL}/api/v1/maps/reverse?latitude=31.6200&longitude=200",
    expected_status=422
)

print("\n====================================")
print("MAPS API TEST SUMMARY")
print("====================================")
print(f"Passed   : {passed}")
print(f"Failed   : {failed}")
print(f"Warnings : {warnings}")
print(f"Total    : {passed + failed + warnings}")
print("====================================")
