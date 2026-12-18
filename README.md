# Let's Travel India AI

> Discover India. Experience More. Travel Smarter.

An AI-powered India Travel Intelligence Platform for exploring destinations, generating personalized itineraries, and accessing travel information.

## Current Implementation Status

- FastAPI backend with versioned REST APIs.
- React frontend powered by Vite.
- PostgreSQL with SQLAlchemy and Alembic migrations.
- JWT-based authentication and refresh-token management.
- AI-powered itinerary generation.
- RAG-based PDF ingestion and retrieval.
- Hybrid search using vector and keyword retrieval.
- Multi-provider LLM architecture: Groq, Azure AI Foundry, and Ollama.

## API Modules

All modules are registered under `/api/v1`:

1. Health Check
2. Authentication
3. Location Management
4. Destination Management
5. Maps and Nearby Discovery
6. RAG PDF Ingestion and Search
7. AI Chat
8. AI Itinerary Generation

## Technology Stack

**Backend:** Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL.

**Frontend:** React, JavaScript, Vite.

**AI & Retrieval:** Sentence Transformers, FAISS, BM25, Groq, Azure AI Foundry, Ollama.

## Project Structure

```text
Lets-Travel-India-AI/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── integrations/
│   │   ├── llm/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   └── migrations/
├── frontend/
│   └── src/
├── scripts/
├── tests/
├── documents/
├── models/
├── .env.example
├── alembic.ini
└── README.md
```

## Local Development

### Backend

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python -m alembic -c alembic.ini upgrade head
uvicorn backend.app.main:app --reload
```

Backend: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

Configure `.env` using `.env.example` as a reference.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Configure `frontend/.env.local` using `frontend/.env.example`.

## Security

- Keep API keys, database credentials, and JWT secrets in environment files.
- Never commit `.env` or `.env.local`.
- Configure production CORS and strong JWT secrets before deployment.

## Validation

- Python dependency consistency check completed.
- Alembic migration consistency check completed.
- Frontend ESLint validation completed.
- Frontend production build completed.
- Automated pytest coverage is not yet established.

## Current Limitations

- Live travel prices and availability are not guaranteed.
- Some destination cards use static frontend content.
- Automatic frontend refresh-token recovery is not implemented.
- Production deployment and configuration are pending.

## Roadmap

- Complete end-to-end frontend/backend validation.
- Expand automated tests.
- Evaluate RAG retrieval quality.
- Complete production security checks.
- Deploy backend and frontend.

## Repository

https://github.com/Anish7718/Lets-Travel-India-AI

## License

License information will be added separately.
