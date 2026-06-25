from typing import Any

from pydantic import BaseModel


class SummaryCards(BaseModel):
    total_reviews: int
    positive_reviews: int
    negative_reviews: int
    neutral_reviews: int
    languages_detected: int
    topics_identified: int
    net_sentiment_score: float


class DistributionItem(BaseModel):
    name: str
    value: int
    fill: str | None = None


class TrendItem(BaseModel):
    date: str
    positive: int
    negative: int
    neutral: int
    net_score: float


class KeywordItem(BaseModel):
    keyword: str
    count: int


class AnalyticsResponse(BaseModel):
    summary: SummaryCards
    sentiment_distribution: list[DistributionItem]
    language_distribution: list[DistributionItem]
    topic_distribution: list[DistributionItem]
    daily_sentiment_trends: list[TrendItem]
    top_keywords: list[KeywordItem]
