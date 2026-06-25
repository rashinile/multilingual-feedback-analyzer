from fastapi import APIRouter

from services.ollama_service import check_ollama_available

router = APIRouter(tags=["health"])


@router.get("/api/health")
async def health_check() -> dict:
    ollama = await check_ollama_available()
    return {
        "status": "healthy",
        "ollama_available": ollama,
        "message": "Multilingual Feedback Analyzer API is running",
    }
