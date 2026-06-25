import json
from datetime import datetime

from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Review
from pipeline.analyzer import AnalysisResult, analyze_batch, analyze_single
from schemas.review import AnalyzeResponse, ReviewResponse


def _to_response(review: Review) -> ReviewResponse:
    try:
        keywords = json.loads(review.keywords) if review.keywords else []
    except json.JSONDecodeError:
        keywords = []
    try:
        entities = json.loads(review.entities) if review.entities else []
    except json.JSONDecodeError:
        entities = []
    return ReviewResponse(
        id=review.id,
        text=review.text,
        language_code=review.language_code,
        language_name=review.language_name,
        sentiment=review.sentiment,
        sentiment_score=review.sentiment_score,
        topic=review.topic,
        keywords=keywords if isinstance(keywords, list) else [],
        entities=entities if isinstance(entities, list) else [],
        source=review.source,
        created_at=review.created_at,
    )


def _analysis_to_review(result: AnalysisResult) -> Review:
    return Review(
        text=result.text,
        language_code=result.language_code,
        language_name=result.language_name,
        sentiment=result.sentiment,
        sentiment_score=result.sentiment_score,
        topic=result.topic,
        keywords=result.keywords_json(),
        entities=result.entities_json(),
        source=result.source,
    )


async def create_from_analysis(
    session: AsyncSession, result: AnalysisResult
) -> AnalyzeResponse:
    review = _analysis_to_review(result)
    session.add(review)
    await session.commit()
    await session.refresh(review)
    resp = _to_response(review)
    return AnalyzeResponse(**resp.model_dump())


async def create_batch(
    session: AsyncSession,
    texts: list[str],
    sources: list[str | None],
) -> tuple[int, int, list[AnalyzeResponse]]:
    results = analyze_batch(texts, sources)
    processed = 0
    failed = 0
    responses: list[AnalyzeResponse] = []

    for result in results:
        if result.error:
            failed += 1
            continue
        try:
            review = _analysis_to_review(result)
            session.add(review)
            await session.flush()
            await session.refresh(review)
            responses.append(
                AnalyzeResponse(**_to_response(review).model_dump())
            )
            processed += 1
        except Exception:
            failed += 1

    await session.commit()
    return processed, failed, responses


async def analyze_and_store(
    session: AsyncSession, text: str, source: str | None = None
) -> AnalyzeResponse:
    result = analyze_single(text, source)
    return await create_from_analysis(session, result)


async def list_reviews(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
    sentiment: str | None = None,
    language: str | None = None,
    topic: str | None = None,
) -> tuple[list[ReviewResponse], int]:
    query = select(Review)
    count_query = select(func.count()).select_from(Review)

    filters = []
    if search:
        pattern = f"%{search}%"
        filters.append(
            or_(
                Review.text.ilike(pattern),
                Review.topic.ilike(pattern),
                Review.source.ilike(pattern),
            )
        )
    if sentiment:
        filters.append(Review.sentiment == sentiment.lower())
    if language:
        filters.append(Review.language_code == language.lower())
    if topic:
        filters.append(Review.topic.ilike(f"%{topic}%"))

    for f in filters:
        query = query.where(f)
        count_query = count_query.where(f)

    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(Review.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(query)
    reviews = result.scalars().all()

    return [_to_response(r) for r in reviews], total


async def delete_review(session: AsyncSession, review_id: int) -> bool:
    result = await session.execute(delete(Review).where(Review.id == review_id))
    await session.commit()
    return result.rowcount > 0
