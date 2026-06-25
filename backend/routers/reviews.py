import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database.session import get_db
from schemas.review import DeleteResponse, ReviewListResponse
from services import review_service

router = APIRouter(prefix="/api", tags=["reviews"])


@router.get("/reviews", response_model=ReviewListResponse)
async def get_reviews(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
    sentiment: str | None = Query(None),
    language: str | None = Query(None),
    topic: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
) -> ReviewListResponse:
    items, total = await review_service.list_reviews(
        db,
        page=page,
        page_size=page_size,
        search=search,
        sentiment=sentiment,
        language=language,
        topic=topic,
    )
    total_pages = max(1, math.ceil(total / page_size)) if total else 1
    return ReviewListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.delete("/reviews/{review_id}", response_model=DeleteResponse)
async def delete_review(
    review_id: int,
    db: AsyncSession = Depends(get_db),
) -> DeleteResponse:
    deleted = await review_service.delete_review(db, review_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Review not found")
    return DeleteResponse(success=True, message="Review deleted successfully")
