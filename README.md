# 🇮🇳 Let's Travel India AI

> Discover India. Experience More. Travel Smarter.

An AI-powered India Travel Intelligence Platform designed to help users explore destinations, generate personalized itineraries, and access travel information through intelligent AI-powered features.

## 🌐 Live Application

**Frontend – Live Demo:**  
https://lets-travel-india-ai.vercel.app/

**Backend – Live API:**  
https://lets-travel-india-ai.onrender.com

**API Documentation:**  
https://lets-travel-india-ai.onrender.com/docs

**GitHub Repository:**  
https://github.com/Anish7718/Lets-Travel-India-AI

## 🚀 Deployment Status

| Component | Technology | Hosting | Status |
|---|---|---|---|
| Frontend | React + Vite | Vercel | 🟢 Deployed |
| Backend | FastAPI | Render | 🟢 Deployed |
| Database | PostgreSQL | Render | 🟢 Available |
| Source Code | Git + GitHub | GitHub | 🟢 Available |

## ✨ Key Features

- AI-powered India travel planning.
- Destination exploration and discovery.
- Personalized itinerary generation.
- JWT-based authentication and refresh-token management.
- PDF ingestion and RAG-based document retrieval.
- Hybrid search using vector and keyword retrieval.
- Multi-provider LLM architecture.
- RESTful APIs using FastAPI.

## 📌 Current Implementation Status

- FastAPI backend with versioned REST APIs.
- React frontend powered by Vite.
- PostgreSQL with SQLAlchemy and Alembic migrations.
- JWT-based authentication.
- AI-powered itinerary generation.
- RAG-based PDF ingestion and retrieval.
- Hybrid search using FAISS and BM25.
- Multi-provider LLM architecture: Groq, Azure AI Foundry, and Ollama.
- Frontend production deployment on Vercel.
- Backend production deployment on Render.

**Note:** Deployment is complete. End-to-end validation of all application features is still in progress.

## 🧩 API Modules

All API modules are registered under `/api/v1`:

1. Health Check
2. Authentication
3. Location Management
4. Destination Management
5. Maps and Nearby Discovery
6. RAG PDF Ingestion and Search
7. AI Chat
8. AI Itinerary Generation

## 🛠️ Technology Stack

**Backend:**  
Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL.

**Frontend:**  
React, JavaScript, Vite, HTML, CSS.

**AI & Retrieval:**  
Sentence Transformers, FAISS, BM25, Groq, Azure AI Foundry, Ollama.

**Deployment & Version Control:**  
Git, GitHub, Render, Vercel.

## 📂 Project Structure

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

## 💻 Local Development

### Backend Setup

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python -m alembic -c alembic.ini upgrade head
uvicorn backend.app.main:app --reload
```

Backend: `http://127.0.0.1:8000`

API Documentation: `http://127.0.0.1:8000/docs`

Configure `.env` using `.env.example` as a reference.

### Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Configure `frontend/.env.local` using `frontend/.env.example`.

For production builds:

```powershell
npm run build
```

## 🔐 Security

- Keep API keys, database credentials, and JWT secrets in environment variables.
- Never commit `.env` or `.env.local`.
- Configure production CORS and strong JWT secrets.
- Protect authenticated endpoints using appropriate access controls.

## ✅ Validation

- Python syntax validation completed for optimized RAG services.
- Alembic migrations successfully executed in production.
- Frontend dependency installation completed.
- Frontend production build completed.
- Backend successfully deployed on Render.
- Frontend successfully deployed on Vercel.
- End-to-end functional testing remains in progress.

## 🗺️ Roadmap

- Complete end-to-end frontend/backend validation.
- Expand automated test coverage.
- Evaluate RAG retrieval quality and performance.
- Optimize production resource consumption.
- Improve authentication and session management.
- Enhance destination data and travel information.

## 📜 License

License information will be added separately.
