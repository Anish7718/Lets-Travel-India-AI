from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    health,
    auth,
    locations,
    destinations,
    maps,
    rag,
    chat,
    itineraries,
)

api_router = APIRouter()

# Health Check API
api_router.include_router(health.router)

# Authentication APIs
api_router.include_router(auth.router)

# Location Management APIs
api_router.include_router(locations.router)

# Destination Management APIs
api_router.include_router(destinations.router)

# Maps & Nearby Discovery APIs
api_router.include_router(maps.router)

# RAG PDF Ingestion and Search APIs
api_router.include_router(rag.router)

# AI Chat API
api_router.include_router(chat.router)

# AI Itinerary Generation APIs
api_router.include_router(itineraries.router)
