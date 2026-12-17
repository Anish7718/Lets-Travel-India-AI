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


from backend.app.schemas.rag import RAGHybridSearchResponse
from backend.app.services.rag_hybrid_service import hybrid_search


@router.post("/hybrid-search", response_model=RAGHybridSearchResponse)
def hybrid_semantic_search(
    payload: RAGSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        results = hybrid_search(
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
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Hybrid search failed.")
