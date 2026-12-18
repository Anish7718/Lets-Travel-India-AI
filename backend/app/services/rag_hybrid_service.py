import os
import re
from pathlib import Path

from rank_bm25 import BM25Okapi
from sqlalchemy.orm import Session

from backend.app.models.rag import Document, DocumentChunk
from backend.app.services.rag_vector_service import search_user_index


# Hugging Face cache configuration
HF_HOME = os.getenv(
    "HF_HOME",
    str(Path.home() / ".cache" / "huggingface"),
)

HF_HUB_CACHE = os.getenv(
    "HF_HUB_CACHE",
    str(Path(HF_HOME) / "hub"),
)

os.environ["HF_HOME"] = HF_HOME
os.environ["HF_HUB_CACHE"] = HF_HUB_CACHE
os.environ["SENTENCE_TRANSFORMERS_HOME"] = HF_HOME


# Retrieval configuration
RRF_K = 60

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_reranker = None


def get_reranker():
    """
    Load Cross-Encoder only when reranking is required.
    """
    global _reranker

    if _reranker is None:
        from sentence_transformers import CrossEncoder

        print("Loading Cross-Encoder reranker...")

        _reranker = CrossEncoder(
            RERANKER_MODEL,
            device="cpu",
        )

        print("Cross-Encoder loaded successfully.")

    return _reranker


def tokenize(text: str) -> list[str]:
    """
    Convert text into lowercase word tokens.
    """
    return re.findall(r"\w+", text.lower())


def reciprocal_rank_fusion(
    rankings: list[list[int]],
    k: int = RRF_K,
) -> dict[int, float]:
    """
    Combine multiple ranked result lists using RRF.
    """
    fused_scores = {}

    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            fused_scores[chunk_id] = (
                fused_scores.get(chunk_id, 0.0)
                + 1.0 / (k + rank)
            )

    return fused_scores


def hybrid_search(
    db: Session,
    user_id: int,
    query: str,
    top_k: int = 5,
):
    """
    Perform hybrid retrieval using:
    1. BM25 keyword search
    2. FAISS vector search
    3. Reciprocal Rank Fusion
    4. Cross-Encoder reranking
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    query_tokens = tokenize(query)

    if not query_tokens:
        raise ValueError(
            "Search query contains no searchable terms."
        )

    # Fetch processed document chunks for this user
    rows = (
        db.query(DocumentChunk, Document)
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

    # 1. BM25 keyword retrieval
    corpus = [
        tokenize(chunk.content)
        for chunk, document in rows
    ]

    bm25 = BM25Okapi(corpus)

    bm25_scores = bm25.get_scores(query_tokens)

    candidate_k = min(
        len(rows),
        max(top_k * 3, 10),
    )

    bm25_indices = sorted(
        range(len(rows)),
        key=lambda index: bm25_scores[index],
        reverse=True,
    )

    bm25_ranking = [
        rows[index][0].id
        for index in bm25_indices
        if bm25_scores[index] > 0
    ][:candidate_k]

    bm25_score_map = {
        chunk.id: float(score)
        for (chunk, document), score in zip(
            rows,
            bm25_scores,
        )
    }

    # 2. FAISS vector retrieval
    vector_results = search_user_index(
        db=db,
        user_id=user_id,
        query=query,
        top_k=candidate_k,
    )

    vector_ranking = [
        result["chunk_id"]
        for result in vector_results
    ]

    vector_result_map = {
        result["chunk_id"]: result
        for result in vector_results
    }

    # 3. Reciprocal Rank Fusion
    fused_scores = reciprocal_rank_fusion(
        [
            bm25_ranking,
            vector_ranking,
        ]
    )

    candidate_ids = sorted(
        fused_scores,
        key=lambda chunk_id: fused_scores[chunk_id],
        reverse=True,
    )[:candidate_k]

    document_map = {
        chunk.id: (chunk, document)
        for chunk, document in rows
    }

    # 4. Prepare reranking candidates
    candidates = []

    for chunk_id in candidate_ids:

        if chunk_id not in document_map:
            continue

        chunk, document = document_map[chunk_id]

        candidates.append({
            "chunk_id": chunk.id,
            "document_id": document.id,
            "filename": document.filename,
            "page_number": (
                chunk.metadata_json or {}
            ).get("page_number"),
            "content": chunk.content,
            "similarity_score": (
                vector_result_map[chunk_id]["similarity_score"]
                if chunk_id in vector_result_map
                else None
            ),
            "bm25_score": bm25_score_map.get(
                chunk_id,
                0.0,
            ),
            "rrf_score": fused_scores[chunk_id],
        })

    if not candidates:
        return []

    # 5. Cross-Encoder reranking
    reranker = get_reranker()

    pairs = [
        [query, item["content"]]
        for item in candidates
    ]

    scores = reranker.predict(
        pairs,
        batch_size=8,
        show_progress_bar=False,
    )

    for item, score in zip(candidates, scores):
        item["reranker_score"] = float(score)

    # 6. Final ranking
    candidates.sort(
        key=lambda item: item["reranker_score"],
        reverse=True,
    )

    return candidates[:top_k]