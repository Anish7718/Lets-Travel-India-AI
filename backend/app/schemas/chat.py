from typing import Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)

    provider: Literal[
        "ollama",
        "azure",
        "groq",
        "ensemble",
    ] = "azure"

    model: str | None = Field(default=None, max_length=150)

    use_rag: bool = True

    top_k: int = Field(default=5, ge=1, le=10)

    fallback_providers: list[
        Literal["ollama", "azure", "groq"]
    ] | None = None

    temperature: float = Field(default=0.3, ge=0, le=1)

    max_tokens: int = Field(default=1000, ge=100, le=3000)


class ChatSource(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    page_number: int | None = None
    content: str
    similarity_score: float | None = None
    bm25_score: float | None = None
    rrf_score: float | None = None
    reranker_score: float | None = None


class ChatResponse(BaseModel):
    query: str
    answer: str
    provider: str
    model: str
    total_sources: int
    sources: list[ChatSource]
    used_rag: bool
