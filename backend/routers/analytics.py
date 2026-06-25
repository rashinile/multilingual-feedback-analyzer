from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database.session import get_db
from schemas.analytics import AnalyticsResponse
from services.analytics_service import get_analytics

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/analytics", response_model=AnalyticsResponse)
async def analytics(
    db: AsyncSession = Depends(get_db),
) -> AnalyticsResponse:
    return await get_analytics(db)
