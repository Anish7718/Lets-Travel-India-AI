from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from getpass import getpass
import sys

import httpx
import pymupdf

from backend.app.db.session import SessionLocal
from backend.app.models.rag import Document

BASE_URL = "http://127.0.0.1:8000"
MAX_SIZE = 20 * 1024 * 1024

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"PASS: {name} {detail}")
    else:
        failed += 1
        print(f"FAIL: {name} {detail}")


def create_test_pdf():
    pdf = pymupdf.open()

    page1 = pdf.new_page()
    page1.insert_text((50, 70), "Punjab Travel Guide")
    page1.insert_text((50, 110), "Explore Amritsar and Punjab tourism.")

    page2 = pdf.new_page()
    page2.insert_text((50, 70), "Travel Information")
    page2.insert_text((50, 110), "Golden Temple is a famous attraction.")

    content = pdf.tobytes()
    pdf.close()

    return content


def main():
    print("\n========== RAG HARDENING TEST ==========\n")

    email = input("Application email: ").strip()
    password = getpass("Application password: ")

    valid_pdf = create_test_pdf()
    document_id = None

    try:
        with httpx.Client(timeout=90) as client:

            # 1. Authentication
            login = client.post(
                f"{BASE_URL}/api/v1/auth/login",
                json={"email": email, "password": password},
            )

            check(
                "Authentication",
                login.status_code == 200,
                f"HTTP {login.status_code}",
            )

            if login.status_code != 200:
                print(login.text)
                return

            token = login.json().get("access_token")

            if not token:
                check("Access token received", False)
                return

            headers = {"Authorization": f"Bearer {token}"}

            # 2. Valid PDF upload
            upload = client.post(
                f"{BASE_URL}/api/v1/rag/documents/upload",
                headers=headers,
                files={
                    "file": (
                        "security_test.pdf",
                        valid_pdf,
                        "application/pdf",
                    )
                },
            )

            check(
                "Valid PDF upload",
                upload.status_code == 201,
                f"HTTP {upload.status_code}",
            )

            if upload.status_code != 201:
                print(upload.text)
                return

            result = upload.json()
            document_id = result.get("document_id")

            check("Document ID returned", document_id is not None)

            check(
                "Correct total_pages returned",
                result.get("total_pages") == 2,
                str(result.get("total_pages")),
            )

            check(
                "Document processed",
                result.get("status") == "processed",
            )

            # 3. Unauthorized upload
            unauthorized = client.post(
                f"{BASE_URL}/api/v1/rag/documents/upload",
                files={
                    "file": (
                        "unauthorized.pdf",
                        valid_pdf,
                        "application/pdf",
                    )
                },
            )

            check(
                "Unauthorized upload rejected",
                unauthorized.status_code == 401,
                f"HTTP {unauthorized.status_code}",
            )

            # 4. Invalid PDF
            invalid = client.post(
                f"{BASE_URL}/api/v1/rag/documents/upload",
                headers=headers,
                files={
                    "file": (
                        "fake.pdf",
                        b"This is not a PDF document.",
                        "application/pdf",
                    )
                },
            )

            check(
                "Invalid PDF rejected",
                invalid.status_code == 400,
                f"HTTP {invalid.status_code}",
            )

            # 5. Oversized PDF
            oversized_content = b"%PDF-" + (
                b"0" * (MAX_SIZE + 1)
            )

            oversized = client.post(
                f"{BASE_URL}/api/v1/rag/documents/upload",
                headers=headers,
                files={
                    "file": (
                        "oversized.pdf",
                        oversized_content,
                        "application/pdf",
                    )
                },
            )

            check(
                "Oversized PDF rejected",
                oversized.status_code == 413,
                f"HTTP {oversized.status_code}",
            )

    except httpx.ConnectError:
        print("\nERROR: Backend is not running.")
        print("Start it using:")
        print("python -m uvicorn backend.app.main:app --reload")
        return

    except httpx.RequestError as exc:
        print(f"\nERROR: HTTP request failed: {exc}")
        return

    # 6. Database verification
    if document_id is not None:
        db = SessionLocal()

        try:
            document = db.get(Document, document_id)

            check(
                "Uploaded document exists in database",
                document is not None,
            )

            check(
                "Database document has processed status",
                document is not None
                and document.status == "processed",
            )

            check(
                "Database file path exists",
                document is not None
                and document.file_path is not None
                and __import__("pathlib").Path(
                    document.file_path
                ).is_file(),
            )

        finally:
            db.close()

    print("\n========== FINAL REPORT ==========")
    print("PASSED:", passed)
    print("FAILED:", failed)

    if failed == 0:
        print("\nRESULT: ALL TESTS PASSED")
    else:
        print("\nRESULT: FIX REQUIRED")

    print("\nNote: Successful upload creates a test document in the database.")


if __name__ == "__main__":
    main()