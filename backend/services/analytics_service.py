import json
from collections import Counter
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Review
from schemas.analytics import (
    AnalyticsResponse,
    DistributionItem,
    KeywordItem,
    SummaryCards,
    TrendItem,
)

CHART_COLORS = {
    "positive": "#22c55e",
    "negative": "#ef4444",
    "neutral": "#f59e0b",
    "default": "#d97706",
}

LANGUAGE_COLORS = [
    "#d97706",
    "#f59e0b",
    "#fbbf24",
    "#fcd34d",
    "#b45309",
    "#92400e",
    "#78350f",
    "#451a03",
]


async def get_analytics(session: AsyncSession) -> AnalyticsResponse:
    result = await session.execute(select(Review))
    reviews = result.scalars().all()

    total = len(reviews)
    positive = sum(1 for r in reviews if r.sentiment == "positive")
    negative = sum(1 for r in reviews if r.sentiment == "negative")
    neutral = sum(1 for r in reviews if r.sentiment == "neutral")
    languages = {r.language_code for r in reviews if r.language_code != "unknown"}
    topics = {r.topic for r in reviews if r.topic}
    net_score = (
        round(sum(r.sentiment_score for r in reviews) / total, 4) if total else 0.0
    )

    summary = SummaryCards(
        total_reviews=total,
        positive_reviews=positive,
        negative_reviews=negative,
        neutral_reviews=neutral,
        languages_detected=len(languages),
        topics_identified=len(topics),
        net_sentiment_score=net_score,
    )

    sentiment_dist = [
        DistributionItem(
            name="Positive",
            value=positive,
            fill=CHART_COLORS["positive"],
        ),
        DistributionItem(
            name="Negative",
            value=negative,
            fill=CHART_COLORS["negative"],
        ),
        DistributionItem(
            name="Neutral",
            value=neutral,
            fill=CHART_COLORS["neutral"],
        ),
    ]

    lang_counter: Counter[str] = Counter()
    for r in reviews:
        name = r.language_name or r.language_code
        lang_counter[name] += 1
    language_dist = [
        DistributionItem(
            name=name,
            value=count,
            fill=LANGUAGE_COLORS[i % len(LANGUAGE_COLORS)],
        )
        for i, (name, count) in enumerate(lang_counter.most_common(10))
    ]

    topic_counter: Counter[str] = Counter()
    for r in reviews:
        topic_counter[r.topic or "general"] += 1
    topic_dist = [
        DistributionItem(
            name=name.replace("_", " ").title(),
            value=count,
            fill=LANGUAGE_COLORS[i % len(LANGUAGE_COLORS)],
        )
        for i, (name, count) in enumerate(topic_counter.most_common(10))
    ]

    daily: dict[str, dict[str, float | int]] = {}
    for r in reviews:
        if not r.created_at:
            continue
        day = r.created_at.strftime("%Y-%m-%d")
        if day not in daily:
            daily[day] = {"positive": 0, "negative": 0, "neutral": 0, "scores": []}
        daily[day][r.sentiment] = int(daily[day][r.sentiment]) + 1
        scores = daily[day]["scores"]
        if isinstance(scores, list):
            scores.append(r.sentiment_score)

    trends = []
    for day in sorted(daily.keys()):
        d = daily[day]
        scores = d["scores"] if isinstance(d["scores"], list) else []
        net = round(sum(scores) / len(scores), 4) if scores else 0.0
        trends.append(
            TrendItem(
                date=day,
                positive=int(d["positive"]),
                negative=int(d["negative"]),
                neutral=int(d["neutral"]),
                net_score=net,
            )
        )

    keyword_counter: Counter[str] = Counter()
    for r in reviews:
        try:
            kws = json.loads(r.keywords) if r.keywords else []
        except json.JSONDecodeError:
            kws = []
        if isinstance(kws, list):
            for kw in kws:
                if isinstance(kw, str) and kw.strip():
                    keyword_counter[kw.lower()] += 1

    top_keywords = [
        KeywordItem(keyword=kw, count=count)
        for kw, count in keyword_counter.most_common(15)
    ]

    return AnalyticsResponse(
        summary=summary,
        sentiment_distribution=sentiment_dist,
        language_distribution=language_dist,
        topic_distribution=topic_dist,
        daily_sentiment_trends=trends,
        top_keywords=top_keywords,
    )


async def build_context_summary(session: AsyncSession) -> str:
    analytics = await get_analytics(session)
    s = analytics.summary

    lines = [
        "=== Multilingual Feedback Analytics Summary ===",
        f"Total reviews: {s.total_reviews}",
        f"Positive: {s.positive_reviews}, Negative: {s.negative_reviews}, Neutral: {s.neutral_reviews}",
        f"Net sentiment score: {s.net_sentiment_score}",
        f"Languages detected: {s.languages_detected}",
        f"Topics identified: {s.topics_identified}",
        "",
        "Sentiment distribution:",
    ]
    for item in analytics.sentiment_distribution:
        lines.append(f"  - {item.name}: {item.value}")

    lines.append("\nTop languages:")
    for item in analytics.language_distribution[:5]:
        lines.append(f"  - {item.name}: {item.value}")

    lines.append("\nTop topics:")
    for item in analytics.topic_distribution[:8]:
        lines.append(f"  - {item.name}: {item.value}")

    lines.append("\nTop keywords:")
    for item in analytics.top_keywords[:10]:
        lines.append(f"  - {item.keyword} ({item.count})")

    if analytics.daily_sentiment_trends:
        lines.append("\nRecent daily trends:")
        for trend in analytics.daily_sentiment_trends[-7:]:
            lines.append(
                f"  - {trend.date}: +{trend.positive} / -{trend.negative} / ~{trend.neutral} (net: {trend.net_score})"
            )

    result = await session.execute(
        select(Review)
        .order_by(Review.created_at.desc())
        .limit(5)
    )
    recent = result.scalars().all()
    if recent:
        lines.append("\nSample recent reviews:")
        for r in recent:
            lines.append(
                f"  [{r.sentiment}] ({r.language_name}) {r.text[:120]}..."
                if len(r.text) > 120
                else f"  [{r.sentiment}] ({r.language_name}) {r.text}"
            )

    return "\n".join(lines)
