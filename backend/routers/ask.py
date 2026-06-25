from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database.session import get_db
from schemas.ask import AskRequest, AskResponse
from services.analytics_service import build_context_summary
from services.ollama_service import ask_mistral, check_ollama_available

router = APIRouter(prefix="/api", tags=["ask"])


@router.post("/ask", response_model=AskResponse)
async def ask_ai(
    body: AskRequest,
    db: AsyncSession = Depends(get_db),
) -> AskResponse:
    context = await build_context_summary(db)
    answer, ollama_ok = await ask_mistral(body.question.strip(), context)
    available = await check_ollama_available()
    return AskResponse(
        answer=answer,
        ollama_available=available and ollama_ok,
        context_summary=context if not available else None,
    )
