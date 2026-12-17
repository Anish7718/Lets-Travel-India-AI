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
        total_pages = len(pdf)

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
            "total_pages": total_pages,
        }

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise
