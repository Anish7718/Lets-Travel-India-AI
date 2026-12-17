import sys
from pathlib import Path
from getpass import getpass

import httpx
import pymupdf

from backend.app.db.session import SessionLocal
from backend.app.models.rag import Document, DocumentChunk

BASE_URL = "http://127.0.0.1:8000"

passed = 0
failed = 0
document_id = None


def check(name, condition, detail=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"PASS: {name} {detail}")
    else:
        failed += 1
        print(f"FAIL: {name} {detail}")


def create_sample_pdf():
    pdf = pymupdf.open()

    page1 = pdf.new_page()
    page1.insert_text(
        (50, 70),
        "Golden Temple Amritsar Travel Guide",
        fontsize=18,
    )
    page1.insert_text(
        (50, 110),
        "The Golden Temple is a famous tourist destination in Punjab, India. "
        "Visitors can explore its architecture, history and cultural heritage.",
        fontsize=12,
    )

    page2 = pdf.new_page()
    page2.insert_text(
        (50, 70),
        "Travel Information",
        fontsize=18,
    )
    page2.insert_text(
        (50, 110),
        "Amritsar offers local Punjabi cuisine, historical attractions "
        "and cultural experiences for travellers.",
        fontsize=12,
    )

    content = pdf.tobytes()
    pdf.close()

    return content


def main():
    global document_id

    print("\n========== RAG END-TO-END TEST ==========\n")

    email = input("Test account email: ").strip()
    password = getpass("Test account password: ")

    if not email or not password:
        print("ERROR: Credentials are required.")
        return

    try:
        pdf_content = create_sample_pdf()
        check("Sample PDF generated in memory", pdf_content.startswith(b"%PDF-"))

    except Exception as exc:
        check("Sample PDF generation", False, str(exc))
        return

    try:
        with httpx.Client(timeout=90) as client:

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

            check("JWT access token received", bool(token))

            if not token:
                return

            headers = {"Authorization": f"Bearer {token}"}

            upload = client.post(
                f"{BASE_URL}/api/v1/rag/documents/upload",
                headers=headers,
                files={
                    "file": (
                        "rag_test_sample.pdf",
                        pdf_content,
                        "application/pdf",
                    )
                },
            )

            check(
                "PDF upload API",
                upload.status_code == 201,
                f"HTTP {upload.status_code}",
            )

            if upload.status_code != 201:
                print("API response:", upload.text)
                return

            result = upload.json()
            document_id = result.get("document_id")

            check("Document ID returned", document_id is not None)

            check(
                "Document processing status",
                result.get("status") == "processed",
                str(result.get("status")),
            )

            check(
                "Chunks returned",
                result.get("total_chunks", 0) > 0,
                str(result.get("total_chunks")),
            )

    except httpx.ConnectError:
        print("\nERROR: Backend is not running.")
        print("Start using: python -m uvicorn backend.app.main:app --reload")
        return

    except httpx.RequestError as exc:
        print(f"\nERROR: HTTP request failed: {exc}")
        return

    if document_id is None:
        return

    db = SessionLocal()

    try:
        document = db.get(Document, document_id)

        check("Document exists in PostgreSQL", document is not None)

        if document is None:
            return

        check(
            "Document status in database",
            document.status == "processed",
            str(document.status),
        )

        check(
            "Document belongs to authenticated user",
            document.user_id is not None,
        )

        chunks = (
            db.query(DocumentChunk)
            .filter(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
            .all()
        )

        check("Chunks saved in PostgreSQL", len(chunks) > 0, str(len(chunks)))

        check(
            "Chunk indexes are sequential",
            [c.chunk_index for c in chunks] == list(range(len(chunks))),
        )

        check(
            "Chunk content is not empty",
            bool(chunks) and all(c.content.strip() for c in chunks),
        )

        metadata = [c.metadata_json or {} for c in chunks]

        pages = {
            item.get("page_number")
            for item in metadata
        }

        check(
            "Page metadata preserved",
            pages == {1, 2},
            str(pages),
        )

        check(
            "Source filename metadata preserved",
            bool(metadata)
            and all(
                item.get("source") == "rag_test_sample.pdf"
                for item in metadata
            ),
        )

        stored_file = Path(document.file_path) if document.file_path else None

        check(
            "Uploaded PDF exists on disk",
            stored_file is not None and stored_file.is_file(),
            str(stored_file),
        )

    finally:
        db.close()

    print("\n========== FINAL TEST REPORT ==========")
    print("Document ID:", document_id)
    print("PASSED:", passed)
    print("FAILED:", failed)

    print(
        "\nRESULT:",
        "ALL TESTS PASSED" if failed == 0 else "SOME TESTS FAILED",
    )

    print("Note: Successful upload creates a database document and stored PDF.")


if __name__ == "__main__":
    main()