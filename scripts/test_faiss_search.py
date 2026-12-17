import json
import getpass
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8000"


def api_request(method, endpoint, data=None, token=None):
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = json.dumps(data).encode() if data is not None else None

    req = urllib.request.Request(
        BASE_URL + endpoint,
        data=body,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as response:
            return response.status, json.loads(response.read())

    except urllib.error.HTTPError as exc:
        try:
            error = json.loads(exc.read().decode())
        except (ValueError, UnicodeDecodeError):
            error = "Unable to parse API error response."

        return exc.code, error

    except urllib.error.URLError as exc:
        print(f"Backend connection failed: {exc}")
        raise SystemExit(1)


def main():
    email = input("Application email: ").strip()
    password = getpass.getpass("Application password: ")

    if not email or not password:
        print("ERROR: Email and password are required.")
        raise SystemExit(1)

    print("\n========== LOGIN ==========")

    status, result = api_request(
        "POST",
        "/api/v1/auth/login",
        {"email": email, "password": password},
    )

    if status != 200:
        print("LOGIN FAILED:", status, result)
        raise SystemExit(1)

    token = result.get("access_token")

    if not token:
        print("LOGIN FAILED: Access token missing.")
        raise SystemExit(1)

    print("PASS: Login successful")

    print("\n========== FAISS INDEX REBUILD ==========")

    status, result = api_request(
        "POST",
        "/api/v1/rag/index/rebuild",
        token=token,
    )

    print("Status:", status)
    print(json.dumps(result, indent=2))

    if status != 200:
        print("INDEXING FAILED")
        raise SystemExit(1)

    print("PASS: Index generated")

    print("\n========== SEMANTIC SEARCH ==========")

    status, result = api_request(
        "POST",
        "/api/v1/rag/search",
        {
            "query": "Golden Temple Amritsar tourism",
            "top_k": 5,
        },
        token,
    )

    print("Status:", status)
    print(json.dumps(result, indent=2))

    if status == 200:
        print("\nPASS: Semantic search working")
    else:
        print("\nFAIL: Semantic search")
        raise SystemExit(1)


if __name__ == "__main__":
    main()