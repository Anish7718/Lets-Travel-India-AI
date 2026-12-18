import os
import getpass
import requests
import secrets

BASE_URL = "http://127.0.0.1:8000/api/v1"
REGISTER_URL = f"{BASE_URL}/auth/register"
LOGIN_URL = f"{BASE_URL}/auth/login"
ME_URL = f"{BASE_URL}/auth/me"
REFRESH_URL = f"{BASE_URL}/auth/refresh"
LOGOUT_URL = f"{BASE_URL}/auth/logout"

# Unique test account for every run
email = f"auth_test_{secrets.token_hex(4)}@example.com"
password = os.environ.get("TEST_USER_PASSWORD")

if not password:
    password = getpass.getpass("Enter test account password: ")

if len(password) < 8:
    raise ValueError("Test password must contain at least 8 characters.")
full_name = "Authentication Test User"

passed = 0
failed = 0


def check(name, condition, details=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name} | {details}")


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


try:
    # 1. Registration
    response = requests.post(
        REGISTER_URL,
        json={
            "full_name": full_name,
            "email": email,
            "password": password,
        },
        timeout=15,
    )

    check(
        "User Registration",
        response.status_code == 201,
        f"Status: {response.status_code}",
    )

    # 2. Login
    response = requests.post(
        LOGIN_URL,
        json={"email": email, "password": password},
        timeout=15,
    )

    check(
        "User Login",
        response.status_code == 200,
        f"Status: {response.status_code}",
    )

    if response.status_code != 200:
        raise RuntimeError("Login failed. Remaining tests cannot continue.")

    tokens = response.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    check(
        "Access and Refresh Tokens Generated",
        bool(access_token) and bool(refresh_token),
    )

    # 3. Get current user profile
    response = requests.get(
        ME_URL,
        headers=auth_header(access_token),
        timeout=15,
    )

    check(
        "Get Current User Profile",
        response.status_code == 200,
        f"Status: {response.status_code}",
    )

    # 4. Missing token
    response = requests.get(ME_URL, timeout=15)

    check(
        "Reject Missing Access Token",
        response.status_code == 401,
        f"Status: {response.status_code}",
    )

    # 5. Invalid token
    response = requests.get(
        ME_URL,
        headers=auth_header("invalid.jwt.token"),
        timeout=15,
    )

    check(
        "Reject Invalid Access Token",
        response.status_code == 401,
        f"Status: {response.status_code}",
    )

    # 6. Refresh token rotation
    old_refresh_token = refresh_token

    response = requests.post(
        REFRESH_URL,
        json={"refresh_token": old_refresh_token},
        timeout=15,
    )

    check(
        "Refresh Access Token",
        response.status_code == 200,
        f"Status: {response.status_code}",
    )

    if response.status_code != 200:
        raise RuntimeError("Refresh failed. Remaining tests cannot continue.")

    new_tokens = response.json()
    new_access_token = new_tokens["access_token"]
    new_refresh_token = new_tokens["refresh_token"]

    check(
        "Refresh Token Rotation",
        new_refresh_token != old_refresh_token,
    )

    # 7. Old refresh token must be rejected
    response = requests.post(
        REFRESH_URL,
        json={"refresh_token": old_refresh_token},
        timeout=15,
    )

    check(
        "Reject Reused Refresh Token",
        response.status_code == 401,
        f"Status: {response.status_code}",
    )

    # 8. New access token should work
    response = requests.get(
        ME_URL,
        headers=auth_header(new_access_token),
        timeout=15,
    )

    check(
        "New Access Token Works",
        response.status_code == 200,
        f"Status: {response.status_code}",
    )

    # 9. Logout
    response = requests.post(
        LOGOUT_URL,
        headers=auth_header(new_access_token),
        timeout=15,
    )

    check(
        "User Logout",
        response.status_code == 200,
        f"Status: {response.status_code}",
    )

    # 10. Previously valid access token must now fail
    response = requests.get(
        ME_URL,
        headers=auth_header(new_access_token),
        timeout=15,
    )

    check(
        "Immediate Access Token Revocation",
        response.status_code == 401,
        f"Status: {response.status_code}",
    )

    # 11. Refresh token must also fail after logout
    response = requests.post(
        REFRESH_URL,
        json={"refresh_token": new_refresh_token},
        timeout=15,
    )

    check(
        "Refresh Token Rejected After Logout",
        response.status_code == 401,
        f"Status: {response.status_code}",
    )

except requests.RequestException as error:
    failed += 1
    print(f"\n[ERROR] API connection failed: {error}")

except Exception as error:
    failed += 1
    print(f"\n[ERROR] Test execution stopped: {error}")

finally:
    print("\n" + "=" * 45)
    print("AUTHENTICATION TEST SUMMARY")
    print("=" * 45)
    print(f"Passed : {passed}")
    print(f"Failed : {failed}")
    print(f"Total  : {passed + failed}")
    print("=" * 45)