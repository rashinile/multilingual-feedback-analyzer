import json
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Review

SAMPLE_REVIEWS = [
    {
        "text": "The product quality exceeded my expectations. Fast shipping and great packaging!",
        "language_code": "en",
        "language_name": "English",
        "sentiment": "positive",
        "sentiment_score": 0.92,
        "topic": "product quality",
        "keywords": ["product", "quality", "shipping", "packaging"],
        "entities": [],
        "source": "amazon",
    },
    {
        "text": "Terrible customer service. I waited 45 minutes on hold and nobody helped me.",
        "language_code": "en",
        "language_name": "English",
        "sentiment": "negative",
        "sentiment_score": -0.88,
        "topic": "customer service",
        "keywords": ["customer service", "wait", "hold"],
        "entities": [],
        "source": "support",
    },
    {
        "text": "La aplicación es muy intuitiva y funciona perfectamente en mi teléfono.",
        "language_code": "es",
        "language_name": "Spanish",
        "sentiment": "positive",
        "sentiment_score": 0.85,
        "topic": "mobile app",
        "keywords": ["aplicación", "intuitiva", "teléfono"],
        "entities": [],
        "source": "app store",
    },
    {
        "text": "Le prix est trop élevé pour ce que vous obtenez. Je ne rachèterai pas.",
        "language_code": "fr",
        "language_name": "French",
        "sentiment": "negative",
        "sentiment_score": -0.79,
        "topic": "pricing",
        "keywords": ["prix", "élevé", "rachèterai"],
        "entities": [],
        "source": "website",
    },
    {
        "text": "Die Lieferung war pünktlich, aber die Verpackung war beschädigt.",
        "language_code": "de",
        "language_name": "German",
        "sentiment": "neutral",
        "sentiment_score": 0.05,
        "topic": "delivery",
        "keywords": ["Lieferung", "Verpackung", "beschädigt"],
        "entities": [],
        "source": "ebay",
    },
    {
        "text": "素晴らしい製品です！使いやすくて、デザインも美しいです。",
        "language_code": "ja",
        "language_name": "Japanese",
        "sentiment": "positive",
        "sentiment_score": 0.91,
        "topic": "product design",
        "keywords": ["製品", "使いやすい", "デザイン"],
        "entities": [],
        "source": "rakuten",
    },
    {
        "text": "O atendimento ao cliente foi excelente. Resolveram meu problema rapidamente.",
        "language_code": "pt",
        "language_name": "Portuguese",
        "sentiment": "positive",
        "sentiment_score": 0.87,
        "topic": "customer service",
        "keywords": ["atendimento", "cliente", "problema"],
        "entities": [],
        "source": "whatsapp",
    },
    {
        "text": "产品质量不错，但是物流太慢了，等了一周才收到。",
        "language_code": "zh-cn",
        "language_name": "Chinese",
        "sentiment": "neutral",
        "sentiment_score": -0.15,
        "topic": "shipping",
        "keywords": ["产品", "质量", "物流"],
        "entities": [],
        "source": "taobao",
    },
    {
        "text": "Il software si blocca continuamente. Ho perso tutti i miei dati.",
        "language_code": "it",
        "language_name": "Italian",
        "sentiment": "negative",
        "sentiment_score": -0.93,
        "topic": "software bugs",
        "keywords": ["software", "blocca", "dati"],
        "entities": [],
        "source": "email",
    },
    {
        "text": "Отличный сервис! Рекомендую всем друзьям и коллегам.",
        "language_code": "ru",
        "language_name": "Russian",
        "sentiment": "positive",
        "sentiment_score": 0.89,
        "topic": "service quality",
        "keywords": ["сервис", "рекомендую", "друзьям"],
        "entities": [],
        "source": "yandex",
    },
    {
        "text": "The battery life is disappointing. It barely lasts 3 hours.",
        "language_code": "en",
        "language_name": "English",
        "sentiment": "negative",
        "sentiment_score": -0.72,
        "topic": "battery life",
        "keywords": ["battery", "life", "hours"],
        "entities": [],
        "source": "amazon",
    },
    {
        "text": "Interface utilisateur moderne et agréable. Navigation fluide.",
        "language_code": "fr",
        "language_name": "French",
        "sentiment": "positive",
        "sentiment_score": 0.81,
        "topic": "user interface",
        "keywords": ["interface", "navigation", "moderne"],
        "entities": [],
        "source": "app store",
    },
]


async def seed_if_empty(session: AsyncSession) -> None:
    result = await session.execute(select(func.count()).select_from(Review))
    count = result.scalar() or 0
    if count > 0:
        return

    base_time = datetime.now(timezone.utc)
    for i, item in enumerate(SAMPLE_REVIEWS):
        review = Review(
            text=item["text"],
            language_code=item["language_code"],
            language_name=item["language_name"],
            sentiment=item["sentiment"],
            sentiment_score=item["sentiment_score"],
            topic=item["topic"],
            keywords=json.dumps(item["keywords"], ensure_ascii=False),
            entities=json.dumps(item["entities"], ensure_ascii=False),
            source=item.get("source"),
            created_at=base_time - timedelta(days=len(SAMPLE_REVIEWS) - i),
        )
        session.add(review)
    await session.commit()
