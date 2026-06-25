import io

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from database.session import get_db
from schemas.review import AnalyzeRequest, AnalyzeResponse, BatchAnalyzeResponse
from services import review_service

router = APIRouter(prefix="/api", tags=["analyze"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_review(
    body: AnalyzeRequest,
    db: AsyncSession = Depends(get_db),
) -> AnalyzeResponse:
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    return await review_service.analyze_and_store(db, body.text.strip(), body.source)


@router.post("/analyze/batch", response_model=BatchAnalyzeResponse)
async def analyze_batch_csv(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> BatchAnalyzeResponse:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid CSV file: {exc}") from exc

    text_col = None
    for col in df.columns:
        if col.strip().lower() == "text":
            text_col = col
            break
    if text_col is None:
        raise HTTPException(status_code=400, detail="CSV must contain a 'text' column")

    source_col = None
    for col in df.columns:
        if col.strip().lower() == "source":
            source_col = col
            break

    texts: list[str] = []
    sources: list[str | None] = []
    for _, row in df.iterrows():
        raw_text = row[text_col]
        if pd.isna(raw_text):
            texts.append("")
            sources.append(None)
            continue
        texts.append(str(raw_text))
        if source_col is not None and not pd.isna(row.get(source_col)):
            sources.append(str(row[source_col]))
        else:
            sources.append(None)

    processed, failed, results = await review_service.create_batch(db, texts, sources)
    return BatchAnalyzeResponse(processed=processed, failed=failed, results=results)
