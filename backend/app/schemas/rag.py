from pydantic import BaseModel, ConfigDict, Field


class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    status: str
    total_chunks: int
    total_pages: int | None = None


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


class RAGHybridSearchResult(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    page_number: int | None = None
    content: str
    similarity_score: float | None = None
    bm25_score: float
    rrf_score: float
    reranker_score: float


class RAGHybridSearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[RAGHybridSearchResult]

