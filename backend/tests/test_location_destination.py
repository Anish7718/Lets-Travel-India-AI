import requests
import secrets

BASE_URL = "http://127.0.0.1:8000/api/v1"

LOCATION_URL = f"{BASE_URL}/locations"
DESTINATION_URL = f"{BASE_URL}/destinations"

session = requests.Session()
suffix = secrets.token_hex(4)

passed = 0
failed = 0

# IDs for cleanup
ids = {
    "state": None,
    "district": None,
    "tehsil": None,
    "city": None,
    "locality": None,
    "category": None,
    "destination": None,
    "image": None,
}


def check(name, condition, details=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name} | {details}")


def api(method, url, **kwargs):
    return session.request(method, url, timeout=20, **kwargs)


def expect(name, response, expected_status):
    check(
        name,
        response.status_code == expected_status,
        f"Expected {expected_status}, received {response.status_code}: "
        f"{response.text[:300]}",
    )


def cleanup():
    print("\n--- CLEANUP ---")

    # Delete child records before parent records
    resources = [
        ("image", f"{DESTINATION_URL}/images/{{}}"),
        ("destination", f"{DESTINATION_URL}/{{}}"),
        ("category", f"{DESTINATION_URL}/categories/{{}}"),
        ("locality", f"{LOCATION_URL}/localities/{{}}"),
        ("city", f"{LOCATION_URL}/cities/{{}}"),
        ("tehsil", f"{LOCATION_URL}/tehsils/{{}}"),
        ("district", f"{LOCATION_URL}/districts/{{}}"),
        ("state", f"{LOCATION_URL}/states/{{}}"),
    ]

    for key, url in resources:
        record_id = ids[key]

        if record_id is None:
            continue

        try:
            response = api("DELETE", url.format(record_id))

            if response.status_code in (200, 204, 404):
                print(f"[CLEANED] {key}")
            else:
                print(
                    f"[CLEANUP WARNING] {key}: "
                    f"{response.status_code} {response.text[:200]}"
                )

        except requests.RequestException as error:
            print(f"[CLEANUP ERROR] {key}: {error}")


try:
    print("\n========== LOCATION MANAGEMENT TESTS ==========\n")

    # 1. Create State
    r = api(
        "POST",
        f"{LOCATION_URL}/states",
        json={
            "name": f"TestState{suffix}",
            "code": f"T{suffix[:8]}",
        },
    )
    expect("Create State", r, 201)

    if r.status_code != 201:
        raise RuntimeError("State creation failed.")

    ids["state"] = r.json()["id"]
    state_id = ids["state"]

    # 2. Get All States
    r = api("GET", f"{LOCATION_URL}/states")
    expect("Get All States", r, 200)
    check("State Present in List", any(x["id"] == state_id for x in r.json()))

    # 3. Get State by ID
    r = api("GET", f"{LOCATION_URL}/states/{state_id}")
    expect("Get State by ID", r, 200)

    # 4. Search State
    r = api(
        "GET",
        f"{LOCATION_URL}/states",
        params={"search": f"TestState{suffix}"},
    )
    expect("Search State", r, 200)
    check("State Search Result", any(x["id"] == state_id for x in r.json()))

    # 5. Update State
    r = api(
        "PUT",
        f"{LOCATION_URL}/states/{state_id}",
        json={"name": f"UpdatedState{suffix}"},
    )
    expect("Update State", r, 200)

    # 6. Create District
    r = api(
        "POST",
        f"{LOCATION_URL}/districts",
        json={
            "state_id": state_id,
            "name": f"TestDistrict{suffix}",
        },
    )
    expect("Create District", r, 201)
    if r.status_code != 201:
        raise RuntimeError("District creation failed.")

    ids["district"] = r.json()["id"]
    district_id = ids["district"]

    # 7. Get Districts by State
    r = api(
        "GET",
        f"{LOCATION_URL}/districts",
        params={"state_id": state_id},
    )
    expect("Get Districts by State", r, 200)
    check("District Parent Relationship", any(x["id"] == district_id for x in r.json()))

    # 8. Search District
    r = api(
        "GET",
        f"{LOCATION_URL}/districts",
        params={"search": f"TestDistrict{suffix}"},
    )
    expect("Search District", r, 200)
    check("District Search Result", any(x["id"] == district_id for x in r.json()))

    # 9. Update District
    r = api(
        "PUT",
        f"{LOCATION_URL}/districts/{district_id}",
        json={"name": f"UpdatedDistrict{suffix}"},
    )
    expect("Update District", r, 200)

    # 10. Parent deletion protection
    r = api("DELETE", f"{LOCATION_URL}/states/{state_id}")
    expect("Prevent State Deletion with Children", r, 409)

    # 11. Create Tehsil
    r = api(
        "POST",
        f"{LOCATION_URL}/tehsils",
        json={
            "district_id": district_id,
            "name": f"TestTehsil{suffix}",
        },
    )
    expect("Create Tehsil", r, 201)
    if r.status_code != 201:
        raise RuntimeError("Tehsil creation failed.")

    ids["tehsil"] = r.json()["id"]
    tehsil_id = ids["tehsil"]

    # 12. Get Tehsils by District
    r = api(
        "GET",
        f"{LOCATION_URL}/tehsils",
        params={"district_id": district_id},
    )
    expect("Get Tehsils by District", r, 200)
    check("Tehsil Parent Relationship", any(x["id"] == tehsil_id for x in r.json()))

    # 13. Update Tehsil
    r = api(
        "PUT",
        f"{LOCATION_URL}/tehsils/{tehsil_id}",
        json={"name": f"UpdatedTehsil{suffix}"},
    )
    expect("Update Tehsil", r, 200)

    # 14. Create City
    r = api(
        "POST",
        f"{LOCATION_URL}/cities",
        json={
            "tehsil_id": tehsil_id,
            "name": f"TestCity{suffix}",
        },
    )
    expect("Create City", r, 201)
    if r.status_code != 201:
        raise RuntimeError("City creation failed.")

    ids["city"] = r.json()["id"]
    city_id = ids["city"]

    # 15. Get Cities by Tehsil
    r = api(
        "GET",
        f"{LOCATION_URL}/cities",
        params={"tehsil_id": tehsil_id},
    )
    expect("Get Cities by Tehsil", r, 200)
    check("City Parent Relationship", any(x["id"] == city_id for x in r.json()))

    # 16. Update City
    r = api(
        "PUT",
        f"{LOCATION_URL}/cities/{city_id}",
        json={"name": f"UpdatedCity{suffix}"},
    )
    expect("Update City", r, 200)

    # 17. Create Locality
    r = api(
        "POST",
        f"{LOCATION_URL}/localities",
        json={
            "city_id": city_id,
            "name": f"TestLocality{suffix}",
            "latitude": 30.67,
            "longitude": 74.75,
        },
    )
    expect("Create Locality", r, 201)
    if r.status_code != 201:
        raise RuntimeError("Locality creation failed.")

    ids["locality"] = r.json()["id"]
    locality_id = ids["locality"]

    # 18. Get Localities by City
    r = api(
        "GET",
        f"{LOCATION_URL}/localities",
        params={"city_id": city_id},
    )
    expect("Get Localities by City", r, 200)
    check("Locality Parent Relationship", any(x["id"] == locality_id for x in r.json()))

    # 19. Search Locality
    r = api(
        "GET",
        f"{LOCATION_URL}/localities",
        params={"search": f"TestLocality{suffix}"},
    )
    expect("Search Locality", r, 200)
    check("Locality Search Result", any(x["id"] == locality_id for x in r.json()))

    # 20. Update Locality
    r = api(
        "PUT",
        f"{LOCATION_URL}/localities/{locality_id}",
        json={
            "name": f"UpdatedLocality{suffix}",
            "latitude": 30.68,
            "longitude": 74.76,
        },
    )
    expect("Update Locality", r, 200)

    # 21. Invalid coordinates
    r = api(
        "POST",
        f"{LOCATION_URL}/localities",
        json={
            "city_id": city_id,
            "name": f"InvalidLocality{suffix}",
            "latitude": 30.67,
        },
    )
    expect("Reject Incomplete Coordinates", r, 422)

    print("\n========== DESTINATION MANAGEMENT TESTS ==========\n")

    # 22. Create Category
    r = api(
        "POST",
        f"{DESTINATION_URL}/categories",
        json={
            "name": f"TestCategory{suffix}",
            "description": "Automated integration test category",
        },
    )
    expect("Create Destination Category", r, 201)
    if r.status_code != 201:
        raise RuntimeError("Category creation failed.")

    ids["category"] = r.json()["id"]
    category_id = ids["category"]

    # 23. Get Categories
    r = api("GET", f"{DESTINATION_URL}/categories")
    expect("Get Destination Categories", r, 200)
    check("Category Present in List", any(x["id"] == category_id for x in r.json()))

    # 24. Search Category
    r = api(
        "GET",
        f"{DESTINATION_URL}/categories",
        params={"search": f"TestCategory{suffix}"},
    )
    expect("Search Category", r, 200)
    check("Category Search Result", any(x["id"] == category_id for x in r.json()))

    # 25. Update Category
    r = api(
        "PUT",
        f"{DESTINATION_URL}/categories/{category_id}",
        json={"name": f"UpdatedCategory{suffix}"},
    )
    expect("Update Category", r, 200)

    # 26. Create Destination
    r = api(
        "POST",
        DESTINATION_URL,
        json={
            "category_id": category_id,
            "locality_id": locality_id,
            "name": f"TestDestination{suffix}",
            "description": "Automated destination test",
            "latitude": 30.68,
            "longitude": 74.76,
            "entry_fee": 100,
            "opening_hours": "09:00 AM - 05:00 PM",
        },
    )
    expect("Create Destination", r, 201)
    if r.status_code != 201:
        raise RuntimeError("Destination creation failed.")

    ids["destination"] = r.json()["id"]
    destination_id = ids["destination"]

    # 27. Get Destinations
    r = api("GET", DESTINATION_URL)
    expect("Get Destinations", r, 200)
    check("Destination Present in List", any(x["id"] == destination_id for x in r.json()))

    # 28. Search Destination
    r = api(
        "GET",
        DESTINATION_URL,
        params={"search": f"TestDestination{suffix}"},
    )
    expect("Search Destination", r, 200)
    check("Destination Search Result", any(x["id"] == destination_id for x in r.json()))

    # 29. Filter by Category
    r = api(
        "GET",
        DESTINATION_URL,
        params={"category_id": category_id},
    )
    expect("Filter Destinations by Category", r, 200)
    check("Category Filter Result", any(x["id"] == destination_id for x in r.json()))

    # 30. Filter by Locality
    r = api(
        "GET",
        DESTINATION_URL,
        params={"locality_id": locality_id},
    )
    expect("Filter Destinations by Locality", r, 200)
    check("Locality Filter Result", any(x["id"] == destination_id for x in r.json()))

    # 31. Update Destination
    r = api(
        "PUT",
        f"{DESTINATION_URL}/{destination_id}",
        json={
            "name": f"UpdatedDestination{suffix}",
            "entry_fee": 150,
        },
    )
    expect("Update Destination", r, 200)

    # 32. Get Destination Detail
    r = api("GET", f"{DESTINATION_URL}/{destination_id}")
    expect("Get Destination Detail", r, 200)

    if r.status_code == 200:
        check("Destination Category in Detail", r.json()["category"]["id"] == category_id)

    # 33. Add Image
    r = api(
        "POST",
        f"{DESTINATION_URL}/{destination_id}/images",
        json={
            "image_url": "https://example.com/test-destination.jpg",
            "caption": "Automated test image",
        },
    )
    expect("Add Destination Image", r, 201)

    if r.status_code == 201:
        ids["image"] = r.json()["id"]

    # 34. Get Images
    r = api("GET", f"{DESTINATION_URL}/{destination_id}/images")
    expect("Get Destination Images", r, 200)
    check("Image Present", any(x["id"] == ids["image"] for x in r.json()))

    # 35. Verify Destination Deletion
    r = api("DELETE", f"{DESTINATION_URL}/{destination_id}")
    expect("Delete Destination", r, 204)
    if r.status_code == 204:
        ids["destination"] = None
        ids["image"] = None

    # 36. Verify Category Deletion
    r = api("DELETE", f"{DESTINATION_URL}/categories/{category_id}")
    expect("Delete Category", r, 204)
    if r.status_code == 204:
        ids["category"] = None

    # 37. Delete Locality
    r = api("DELETE", f"{LOCATION_URL}/localities/{locality_id}")
    expect("Delete Locality", r, 204)
    if r.status_code == 204:
        ids["locality"] = None

    # 38. Delete City
    r = api("DELETE", f"{LOCATION_URL}/cities/{city_id}")
    expect("Delete City", r, 204)
    if r.status_code == 204:
        ids["city"] = None

    # 39. Delete Tehsil
    r = api("DELETE", f"{LOCATION_URL}/tehsils/{tehsil_id}")
    expect("Delete Tehsil", r, 204)
    if r.status_code == 204:
        ids["tehsil"] = None

    # 40. Delete District
    r = api("DELETE", f"{LOCATION_URL}/districts/{district_id}")
    expect("Delete District", r, 204)
    if r.status_code == 204:
        ids["district"] = None

    # 41. Delete State
    r = api("DELETE", f"{LOCATION_URL}/states/{state_id}")
    expect("Delete State", r, 204)
    if r.status_code == 204:
        ids["state"] = None


except requests.RequestException as error:
    failed += 1
    print(f"\n[ERROR] API connection error: {error}")

except Exception as error:
    failed += 1
    print(f"\n[ERROR] Test execution stopped: {error}")

finally:
    cleanup()

    print("\n" + "=" * 45)
    print("LOCATION & DESTINATION TEST SUMMARY")
    print("=" * 45)
    print(f"Passed : {passed}")
    print(f"Failed : {failed}")
    print(f"Total  : {passed + failed}")
    print("=" * 45)