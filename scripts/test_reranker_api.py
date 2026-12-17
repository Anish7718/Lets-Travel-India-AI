import json
import getpass
import urllib.request
import urllib.error
import os

BASE_URL = "http://127.0.0.1:8000"

os.environ["HF_HOME"] = r"E:\AI_Models\HuggingFace"
os.environ["HF_HUB_CACHE"] = r"E:\AI_Models\HuggingFace\hub"

def api_request(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = json.dumps(body).encode() if body else None

    req = urllib.request.Request(
        BASE_URL + path,
        data=data,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            return response.status, json.loads(response.read())

    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())

    except Exception as exc:
        return None, {"detail": str(exc)}


print("\n===== RERANKER API INTEGRATION TEST =====")

email = input("Application email: ")
password = getpass.getpass("Application password: ")

# Login
status, data = api_request(
    "POST",
    "/api/v1/auth/login",
    {"email": email, "password": password}
)

if status != 200:
    print("[FAIL] Login:", data)
    raise SystemExit(1)

token = data["access_token"]
print("[PASS] Login successful")

# Hybrid search with reranker
status, data = api_request(
    "POST",
    "/api/v1/rag/hybrid-search",
    {
        "query": "Golden Temple Amritsar tourism",
        "top_k": 5
    },
    token
)

if status != 200:
    print("[FAIL] Hybrid Search:", status, data)
    raise SystemExit(1)

print("[PASS] Hybrid Search API:", status)

results = data.get("results", [])

if not results:
    print("[FAIL] No search results")
    raise SystemExit(1)

print("[PASS] Results received:", len(results))

# Reranker score validation
for item in results:
    print(
        f"\nChunk: {item['chunk_id']}"
        f"\nFile: {item['filename']}"
        f"\nRRF Score: {item['rrf_score']}"
        f"\nReranker Score: {item.get('reranker_score')}"
    )

scores_present = all(
    isinstance(item.get("reranker_score"), (int, float))
    for item in results
)

sorted_correctly = all(
    results[i]["reranker_score"] >= results[i + 1]["reranker_score"]
    for i in range(len(results) - 1)
)

print("\n[PASS]" if scores_present else "\n[FAIL]",
      "Reranker scores available")

print("[PASS]" if sorted_correctly else "[FAIL]",
      "Results sorted by reranker score")

if scores_present and sorted_correctly:
    print("\nALL RERANKER API TESTS PASSED!")
else:
    print("\nRERANKER API TEST FAILED")
