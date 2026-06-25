from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1)
    source: str | None = None


class AnalyzeResponse(BaseModel):
    id: int
    text: str
    language_code: str
    language_name: str
    sentiment: str
    sentiment_score: float
    topic: str
    keywords: list[str]
    entities: list[dict[str, str]]
    source: str | None
    created_at: datetime


class BatchAnalyzeResponse(BaseModel):
    processed: int
    failed: int
    results: list[AnalyzeResponse]


class ReviewResponse(BaseModel):
    id: int
    text: str
    language_code: str
    language_name: str
    sentiment: str
    sentiment_score: float
    topic: str
    keywords: list[str]
    entities: list[dict[str, str]]
    source: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ReviewListResponse(BaseModel):
    items: list[ReviewResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class DeleteResponse(BaseModel):
    success: bool
    message: str
