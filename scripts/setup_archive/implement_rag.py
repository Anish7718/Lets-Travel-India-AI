from pathlib import Path
import re
import shutil
import uuid
import compileall
import sys

ROOT = Path.cwd()
BACKEND = ROOT / "backend"
APP = BACKEND / "app"

SERVICE = APP / "services" / "rag_ingestion_service.py"
ENDPOINT = APP / "api" / "v1" / "endpoints" / "rag.py"
SCHEMA = APP / "schemas" / "rag.py"
ROUTER = APP / "api" / "v1" / "router.py"

STORAGE = BACKEND / "storage" / "uploads"
BACKUP = ROOT / "backup_rag_ingestion"

if not ROUTER.exists():
    print(f"ERROR: Router file missing: {ROUTER}")
    sys.exit(1)

if SERVICE.exists() or ENDPOINT.exists() or SCHEMA.exists():
    print("ERROR: A RAG implementation file already exists.")
    print("Script stopped to prevent overwriting existing work.")
    sys.exit(1)

BACKUP.mkdir(exist_ok=True)

shutil.copy2(ROUTER, BACKUP / "router.py")

SERVICE.parent.mkdir(parents=True, exist_ok=True)
ENDPOINT.parent.mkdir(parents=True, exist_ok=True)
SCHEMA.parent.mkdir(parents=True, exist_ok=True)
STORAGE.mkdir(parents=True, exist_ok=True)

service_code = r'''
import re
import uuid
from pathlib import Path

import pymupdf
from sqlalchemy.orm import Session

from backend.app.models.rag import Document, DocumentChunk

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "storage" / "uploads"

MAX_FILE_SIZE = 20 * 1024 * 1024
MAX_PAGES = 200

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def create_chunks(text: str, page_number: int):
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        content = text[start:end].strip()

        if content:
            chunks.append({
                "content": content,
                "page_number": page_number,
            })

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def ingest_pdf(
    db: Session,
    content: bytes,
    original_filename: str,
    user_id: int,
):
    if len(content) > MAX_FILE_SIZE:
        raise ValueError("PDF exceeds the 20 MB file size limit.")

    if not content.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file signature.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / stored_filename

    document = None

    try:
        pdf = pymupdf.open(stream=content, filetype="pdf")

        try:
            if pdf.is_encrypted:
                raise ValueError("Encrypted PDFs are not supported.")

            if len(pdf) == 0 or len(pdf) > MAX_PAGES:
                raise ValueError("PDF must contain between 1 and 200 pages.")

            extracted_chunks = []

            for page_index, page in enumerate(pdf):
                page_text = clean_text(page.get_text("text"))

                if page_text:
                    extracted_chunks.extend(
                        create_chunks(page_text, page_index + 1)
                    )

        finally:
            pdf.close()

        if not extracted_chunks:
            raise ValueError(
                "No extractable text found. Scanned PDFs require OCR."
            )

        document = Document(
            user_id=user_id,
            filename=Path(original_filename).name[:255],
            file_path=str(file_path),
            mime_type="application/pdf",
            status="processing",
        )

        db.add(document)
        db.flush()

        file_path.write_bytes(content)

        for index, chunk in enumerate(extracted_chunks):
            db.add(
                DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    content=chunk["content"],
                    metadata_json={
                        "page_number": chunk["page_number"],
                        "source": Path(original_filename).name,
                    },
                )
            )

        document.status = "processed"
        db.commit()
        db.refresh(document)

        return {
            "document_id": document.id,
            "filename": document.filename,
            "status": document.status,
            "total_chunks": len(extracted_chunks),
            "total_pages": len(pdf) if False else None,
        }

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise
'''

schema_code = r'''
from pydantic import BaseModel, ConfigDict


class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    status: str
    total_chunks: int
    total_pages: int | None = None
'''

endpoint_code = r'''
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from pathlib import Path

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.schemas.rag import DocumentUploadResponse
from backend.app.services.rag_ingestion_service import (
    ingest_pdf,
    MAX_FILE_SIZE,
)

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post(
    "/documents/upload",
    response_model=DocumentUploadResponse,
    status_code=201,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filename = Path(file.filename or "").name

    if not filename or Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Only PDF files are allowed.")

    if file.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(400, "Invalid PDF content type.")

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(413, "PDF exceeds the 20 MB limit.")

    try:
        result = ingest_pdf(
            db=db,
            content=content,
            original_filename=filename,
            user_id=current_user.id,
        )
        return result

    except ValueError as exc:
        raise HTTPException(400, str(exc))

    except Exception:
        raise HTTPException(
            500,
            "Document ingestion failed. No document was saved."
        )

    finally:
        await file.close()
'''

for path, code in [
    (SERVICE, service_code),
    (SCHEMA, schema_code),
    (ENDPOINT, endpoint_code),
]:
    path.write_text(code.strip() + "\n", encoding="utf-8")
    print(f"CREATED: {path.relative_to(ROOT)}")

router_text = ROUTER.read_text(encoding="utf-8")

if "from backend.app.api.v1.endpoints import (" not in router_text:
    print("ERROR: Unexpected router structure. Restoring backup.")
    shutil.copy2(BACKUP / "router.py", ROUTER)
    sys.exit(1)

router_text = router_text.replace(
    "    maps,\n)",
    "    maps,\n    rag,\n)",
    1,
)

if "api_router.include_router(rag.router)" not in router_text:
    router_text += "\n# RAG PDF Ingestion API\napi_router.include_router(rag.router)\n"

ROUTER.write_text(router_text, encoding="utf-8")

print("\nRouter updated.")

print("\nRunning Python syntax validation...")

if not compileall.compile_dir(str(APP), quiet=1):
    print("FAILED: Python syntax validation.")
    shutil.copy2(BACKUP / "router.py", ROUTER)
    sys.exit(1)

print("PASS: Python syntax validation.")

print("\nChecking required dependencies...")

try:
    import pymupdf
    import multipart
    print("PASS: PyMuPDF and python-multipart available.")
except ImportError as exc:
    print(f"FAILED: {exc}")
    sys.exit(1)

print("\nChecking storage directory...")

if STORAGE.exists():
    print(f"PASS: {STORAGE.relative_to(ROOT)}")
else:
    print("FAILED: Storage directory missing.")
    sys.exit(1)

print("\n======================================")
print("RAG PDF INGESTION IMPLEMENTATION DONE")
print("======================================")
print("Backup:", BACKUP)
print("Next: API import and database validation.")

