from pathlib import Path
import shutil
import sys
import compileall

ROOT = Path.cwd()
APP = ROOT / "backend" / "app"

SERVICE = APP / "services" / "rag_vector_service.py"
ENDPOINT = APP / "api" / "v1" / "endpoints" / "rag.py"
SCHEMA = APP / "schemas" / "rag.py"

BACKUP = ROOT / "backup_rag_vector"

required = [
    ENDPOINT,
    SCHEMA,
    APP / "models" / "rag.py",
    APP / "models" / "user.py",
]

for path in required:
    if not path.exists():
        print("ERROR: Missing required file:", path)
        sys.exit(1)

if SERVICE.exists():
    print("ERROR: Vector service already exists. Stopping to prevent overwrite.")
    sys.exit(1)

endpoint_text = ENDPOINT.read_text(encoding="utf-8")

if "/index/rebuild" in endpoint_text or "/search" in endpoint_text:
    print("ERROR: Vector routes may already exist. Stopping.")
    sys.exit(1)

BACKUP.mkdir(exist_ok=True)

for path in [ENDPOINT, SCHEMA]:
    shutil.copy2(path, BACKUP / path.name)

print("PASS: Existing files backed up.")

service_code = r'''
import json
import os
import uuid
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session

from backend.app.models.rag import Document, DocumentChunk

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
BATCH_SIZE = 16

INDEX_ROOT = (
    Path(__file__).resolve().parents[2]
    / "storage"
    / "faiss"
)

_model = None


def get_model():
    global _model

    if _model is None:
        _model = SentenceTransformer(
            MODEL_NAME,
            device="cpu",
        )

    return _model


def get_user_index_dir(user_id: int) -> Path:
    return INDEX_ROOT / f"user_{user_id}"


def rebuild_user_index(db: Session, user_id: int):
    rows = (
        db.query(DocumentChunk)
        .join(
            Document,
            DocumentChunk.document_id == Document.id,
        )
        .filter(
            Document.user_id == user_id,
            Document.status == "processed",
        )
        .order_by(DocumentChunk.id)
        .all()
    )

    if not rows:
        raise ValueError(
            "No processed document chunks found for this user."
        )

    model = get_model()

    texts = [row.content for row in rows]

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32,
    )

    if embeddings.shape != (
        len(rows),
        EMBEDDING_DIMENSION,
    ):
        raise RuntimeError("Unexpected embedding dimensions.")

    if not np.isfinite(embeddings).all():
        raise RuntimeError("Invalid embedding values detected.")

    chunk_ids = np.asarray(
        [row.id for row in rows],
        dtype=np.int64,
    )

    base_index = faiss.IndexFlatIP(EMBEDDING_DIMENSION)
    index = faiss.IndexIDMap2(base_index)

    index.add_with_ids(embeddings, chunk_ids)

    index_dir = get_user_index_dir(user_id)
    index_dir.mkdir(parents=True, exist_ok=True)

    index_path = index_dir / "index.faiss"
    temp_index = index_dir / f"index_{uuid.uuid4().hex}.tmp"

    try:
        faiss.write_index(index, str(temp_index))
        os.replace(temp_index, index_path)

        metadata = {
            "user_id": user_id,
            "model": MODEL_NAME,
            "dimension": EMBEDDING_DIMENSION,
            "total_vectors": index.ntotal,
        }

        metadata_path = index_dir / "metadata.json"
        temp_metadata = index_dir / f"metadata_{uuid.uuid4().hex}.tmp"

        temp_metadata.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8",
        )

        os.replace(temp_metadata, metadata_path)

    finally:
        if temp_index.exists():
            temp_index.unlink()

    return {
        "user_id": user_id,
        "total_vectors": index.ntotal,
        "dimension": EMBEDDING_DIMENSION,
        "index_path": str(index_path),
    }


def search_user_index(
    db: Session,
    user_id: int,
    query: str,
    top_k: int = 5,
):
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    index_dir = get_user_index_dir(user_id)
    index_path = index_dir / "index.faiss"
    metadata_path = index_dir / "metadata.json"

    if not index_path.is_file() or not metadata_path.is_file():
        raise ValueError(
            "FAISS index not found. Rebuild your index first."
        )

    metadata = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    if metadata.get("user_id") != user_id:
        raise RuntimeError("Index ownership validation failed.")

    if metadata.get("model") != MODEL_NAME:
        raise RuntimeError("Embedding model mismatch.")

    index = faiss.read_index(str(index_path))

    model = get_model()

    query_vector = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    query_vector = np.asarray(
        query_vector,
        dtype=np.float32,
    )

    scores, ids = index.search(
        query_vector,
        min(top_k, index.ntotal),
    )

    valid_ids = [
        int(chunk_id)
        for chunk_id in ids[0]
        if chunk_id != -1
    ]

    if not valid_ids:
        return []

    chunks = (
        db.query(DocumentChunk, Document)
        .join(
            Document,
            DocumentChunk.document_id == Document.id,
        )
        .filter(
            DocumentChunk.id.in_(valid_ids),
            Document.user_id == user_id,
            Document.status == "processed",
        )
        .all()
    )

    chunk_map = {
        chunk.id: (chunk, document)
        for chunk, document in chunks
    }

    results = []

    for chunk_id, score in zip(ids[0], scores[0]):
        chunk_id = int(chunk_id)

        if chunk_id not in chunk_map:
            continue

        chunk, document = chunk_map[chunk_id]

        metadata_json = chunk.metadata_json or {}

        results.append({
            "chunk_id": chunk.id,
            "document_id": document.id,
            "filename": document.filename,
            "page_number": metadata_json.get("page_number"),
            "content": chunk.content,
            "similarity_score": float(score),
        })

    return results
'''

schema_additions = r'''

class RAGIndexResponse(BaseModel):
    user_id: int
    total_vectors: int
    dimension: int
    index_path: str


class RAGSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=10)


class RAGSearchResult(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    page_number: int | None = None
    content: str
    similarity_score: float


class RAGSearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[RAGSearchResult]
'''

schema_text = SCHEMA.read_text(encoding="utf-8")

if "class RAGIndexResponse" not in schema_text:
    SCHEMA.write_text(
        schema_text.rstrip() + "\n" + schema_additions,
        encoding="utf-8",
    )

print("PASS: RAG schemas updated.")

endpoint_additions = r'''

# RAG Vector Search APIs

from backend.app.schemas.rag import (
    RAGIndexResponse,
    RAGSearchRequest,
    RAGSearchResponse,
)

from backend.app.services.rag_vector_service import (
    rebuild_user_index,
    search_user_index,
)


@router.post(
    "/index/rebuild",
    response_model=RAGIndexResponse,
)
def rebuild_index(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return rebuild_user_index(
            db=db,
            user_id=current_user.id,
        )

    except ValueError as exc:
        raise HTTPException(400, str(exc))

    except Exception:
        raise HTTPException(
            500,
            "FAISS index generation failed.",
        )


@router.post(
    "/search",
    response_model=RAGSearchResponse,
)
def semantic_search(
    payload: RAGSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        results = search_user_index(
            db=db,
            user_id=current_user.id,
            query=payload.query,
            top_k=payload.top_k,
        )

        return {
            "query": payload.query,
            "total_results": len(results),
            "results": results,
        }

    except ValueError as exc:
        raise HTTPException(400, str(exc))

    except Exception:
        raise HTTPException(
            500,
            "Semantic search failed.",
        )
'''

ENDPOINT.write_text(
    endpoint_text.rstrip() + "\n" + endpoint_additions,
    encoding="utf-8",
)

print("PASS: RAG endpoints updated.")

SERVICE.write_text(
    service_code.strip() + "\n",
    encoding="utf-8",
)

print("PASS: FAISS vector service created.")

# Requirements registration
requirements = ROOT / "backend" / "requirements.txt"
req_text = requirements.read_text(encoding="utf-8")

packages = [
    "sentence-transformers==6.3.0",
    "faiss-cpu==1.16.1",
]

for package in packages:
    if package not in req_text:
        req_text += "\n" + package

requirements.write_text(req_text, encoding="utf-8")

print("PASS: Requirements verified.")

print("\n========== SYNTAX VALIDATION ==========")

if not compileall.compile_dir(str(APP), quiet=1):
    print("FAIL: Python syntax error.")
    print("Backup:", BACKUP)
    sys.exit(1)

print("PASS: Python syntax validation.")

print("\n========== IMPORT VALIDATION ==========")

try:
    from backend.app.services.rag_vector_service import (
        rebuild_user_index,
        search_user_index,
    )

    from backend.app.main import app

    print("PASS: Vector service imports")
    print("PASS: FastAPI application imports")

    paths = app.openapi()["paths"]

    for path in [
        "/api/v1/rag/index/rebuild",
        "/api/v1/rag/search",
    ]:
        if path in paths:
            print("PASS:", path)
        else:
            raise RuntimeError(f"Missing API route: {path}")

except Exception as exc:
    print("FAIL:", repr(exc))
    print("Review backup:", BACKUP)
    sys.exit(1)

print("\n======================================")
print("FAISS SEMANTIC SEARCH IMPLEMENTED")
print("======================================")
print("Backup:", BACKUP)
print("Next: Real database indexing and API tests.")
