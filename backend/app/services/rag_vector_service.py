import json
import os
import uuid
from pathlib import Path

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
    """
    Load SentenceTransformer only when required.
    """
    global _model

    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(
            MODEL_NAME,
            device="cpu",
        )

    return _model


def get_user_index_dir(user_id: int) -> Path:
    """
    Return the FAISS index directory for a specific user.
    """
    return INDEX_ROOT / f"user_{user_id}"


def rebuild_user_index(db: Session, user_id: int):
    """
    Generate embeddings and rebuild the user's FAISS index.
    """
    import faiss
    import numpy as np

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
        raise RuntimeError(
            "Unexpected embedding dimensions."
        )

    if not np.isfinite(embeddings).all():
        raise RuntimeError(
            "Invalid embedding values detected."
        )

    chunk_ids = np.asarray(
        [row.id for row in rows],
        dtype=np.int64,
    )

    base_index = faiss.IndexFlatIP(
        EMBEDDING_DIMENSION
    )

    index = faiss.IndexIDMap2(base_index)

    index.add_with_ids(
        embeddings,
        chunk_ids,
    )

    index_dir = get_user_index_dir(user_id)
    index_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    index_path = index_dir / "index.faiss"

    temp_index = (
        index_dir / f"index_{uuid.uuid4().hex}.tmp"
    )

    try:
        faiss.write_index(
            index,
            str(temp_index),
        )

        os.replace(
            temp_index,
            index_path,
        )

        metadata = {
            "user_id": user_id,
            "model": MODEL_NAME,
            "dimension": EMBEDDING_DIMENSION,
            "total_vectors": index.ntotal,
        }

        metadata_path = index_dir / "metadata.json"

        temp_metadata = (
            index_dir / f"metadata_{uuid.uuid4().hex}.tmp"
        )

        temp_metadata.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8",
        )

        os.replace(
            temp_metadata,
            metadata_path,
        )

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
    """
    Search the user's FAISS index using semantic similarity.
    """
    import faiss
    import numpy as np

    if not query or not query.strip():
        raise ValueError(
            "Search query cannot be empty."
        )

    if top_k <= 0:
        raise ValueError(
            "top_k must be greater than zero."
        )

    index_dir = get_user_index_dir(user_id)

    index_path = index_dir / "index.faiss"
    metadata_path = index_dir / "metadata.json"

    if (
        not index_path.is_file()
        or not metadata_path.is_file()
    ):
        raise ValueError(
            "FAISS index not found. Rebuild your index first."
        )

    metadata = json.loads(
        metadata_path.read_text(
            encoding="utf-8"
        )
    )

    if metadata.get("user_id") != user_id:
        raise RuntimeError(
            "Index ownership validation failed."
        )

    if metadata.get("model") != MODEL_NAME:
        raise RuntimeError(
            "Embedding model mismatch."
        )

    index = faiss.read_index(
        str(index_path)
    )

    if index.ntotal == 0:
        return []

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

    for chunk_id, score in zip(
        ids[0],
        scores[0],
    ):
        chunk_id = int(chunk_id)

        if chunk_id not in chunk_map:
            continue

        chunk, document = chunk_map[chunk_id]

        metadata_json = chunk.metadata_json or {}

        results.append({
            "chunk_id": chunk.id,
            "document_id": document.id,
            "filename": document.filename,
            "page_number": metadata_json.get(
                "page_number"
            ),
            "content": chunk.content,
            "similarity_score": float(score),
        })

    return results