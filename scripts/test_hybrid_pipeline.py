import json
import getpass
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8000"
API_PREFIX = "/api/v1"

passed = 0
failed = 0


def check(name, condition, details=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"[PASS] {name} {details}")
    else:
        failed += 1
        print(f"[FAIL] {name} {details}")


def request(method, path, body=None, token=None):
    url = BASE_URL + path

    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = json.dumps(body).encode("utf-8") if body is not None else None

    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw else {}

    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            result = json.loads(raw)
        except json.JSONDecodeError:
            result = {"detail": raw}
        return exc.code, result

    except Exception as exc:
        return None, {"detail": str(exc)}


print("\n======================================")
print(" LET'S TRAVEL INDIA - RAG VALIDATION")
print("======================================\n")

# 1. Backend availability
status, data = request("GET", "/openapi.json")
check("Backend availability", status == 200)

if status != 200:
    print("\nBackend is unavailable. Start Uvicorn first.")
    raise SystemExit(1)

# 2. Endpoint registration
paths = data.get("paths", {})

check(
    "Login endpoint registered",
    "/api/v1/auth/login" in paths,
)

check(
    "Hybrid Search endpoint registered",
    "/api/v1/rag/hybrid-search" in paths,
)

# 3. Unauthenticated request
status, data = request(
    "POST",
    API_PREFIX + "/rag/hybrid-search",
    {"query": "Golden Temple Amritsar tourism", "top_k": 5},
)

check("Unauthenticated request rejected", status == 401)

# 4. Login
email = input("\nRegistered application email: ").strip()
password = getpass.getpass("Application password: ")

status, data = request(
    "POST",
    API_PREFIX + "/auth/login",
    {"email": email, "password": password},
)

check("Login successful", status == 200)

if status != 200:
    print("Login response:", data)
    raise SystemExit(1)

token = data.get("access_token")

check("Access token received", bool(token))

if not token:
    raise SystemExit(1)

# 5. Token validation
status, data = request(
    "GET",
    API_PREFIX + "/auth/me",
    token=token,
)

check("JWT authentication validated", status == 200)

# 6. Hybrid search
query = "Golden Temple Amritsar tourism"

status, data = request(
    "POST",
    API_PREFIX + "/rag/hybrid-search",
    {"query": query, "top_k": 5},
    token=token,
)

check("Hybrid Search HTTP 200", status == 200)

if status == 200:
    results = data.get("results", [])

    check("Search response has results", len(results) > 0)

    check(
        "Total results count is correct",
        data.get("total_results") == len(results),
    )

    if results:
        first = results[0]

        check("Chunk ID available", first.get("chunk_id") is not None)
        check("Document ID available", first.get("document_id") is not None)
        check("Filename available", bool(first.get("filename")))
        check("Content available", bool(first.get("content")))

        check(
            "BM25 score available",
            isinstance(first.get("bm25_score"), (int, float)),
        )

        check(
            "RRF score available",
            isinstance(first.get("rrf_score"), (int, float)),
        )

        check(
            "Similarity score available",
            first.get("similarity_score") is not None,
        )

        print("\nTop search results:")
        for item in results:
            print(
                f"Chunk={item.get('chunk_id')} | "
                f"File={item.get('filename')} | "
                f"BM25={item.get('bm25_score')} | "
                f"FAISS={item.get('similarity_score')} | "
                f"RRF={item.get('rrf_score')}"
            )

else:
    print("Hybrid Search response:", data)

# 7. Final summary
print("\n======================================")
print(" VALIDATION SUMMARY")
print("======================================")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total:  {passed + failed}")

if failed == 0:
    print("\nALL CHECKS PASSED!")
else:
    print("\nSOME CHECKS FAILED. Review the errors above.")

