import logging
from typing import Any

from pipeline.singleton import SingletonMeta

logger = logging.getLogger(__name__)

SENTIMENT_LABELS = {0: "negative", 1: "neutral", 2: "positive"}
SENTIMENT_SCORES = {"negative": -1.0, "neutral": 0.0, "positive": 1.0}


class SentimentAnalyzer(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._pipeline = None
        self._load_error: str | None = None

    def _ensure_loaded(self) -> bool:
        if self._pipeline is not None:
            return True
        if self._load_error is not None:
            return False
        try:
            from transformers import pipeline

            self._pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                top_k=None,
            )
            logger.info("Sentiment model loaded successfully")
            return True
        except Exception as exc:
            self._load_error = str(exc)
            logger.warning("Failed to load sentiment model: %s", exc)
            return False

    def analyze(self, text: str) -> tuple[str, float]:
        if not self._ensure_loaded():
            return _fallback_sentiment(text)
        try:
            results: list[dict[str, Any]] = self._pipeline(text[:512])[0]
            if not results:
                return "neutral", 0.0
            best = max(results, key=lambda r: r["score"])
            label_raw = best["label"].lower()
            label = _map_label(label_raw)
            confidence = float(best["score"])
            base_score = SENTIMENT_SCORES.get(label, 0.0)
            score = base_score * confidence
            return label, round(score, 4)
        except Exception as exc:
            logger.warning("Sentiment analysis failed: %s", exc)
            return _fallback_sentiment(text)


def _map_label(label: str) -> str:
    label = label.lower()
    if "pos" in label or label == "label_2":
        return "positive"
    if "neg" in label or label == "label_0":
        return "negative"
    if "neu" in label or label == "label_1":
        return "neutral"
    if label in SENTIMENT_LABELS.values():
        return label
    return "neutral"


def _fallback_sentiment(text: str) -> tuple[str, float]:
    positive_words = {
        "good",
        "great",
        "excellent",
        "amazing",
        "love",
        "perfect",
        "wonderful",
        "fantastic",
        "happy",
        "best",
        "excelente",
        "genial",
        "parfait",
        "super",
        "gut",
        "toll",
        "素晴らしい",
        "отличный",
    }
    negative_words = {
        "bad",
        "terrible",
        "awful",
        "hate",
        "worst",
        "horrible",
        "poor",
        "slow",
        "broken",
        "disappointing",
        "mauvais",
        "schlecht",
        "terrible",
        "horrible",
        "pessimo",
    }
    lower = text.lower()
    pos = sum(1 for w in positive_words if w in lower)
    neg = sum(1 for w in negative_words if w in lower)
    if pos > neg:
        return "positive", min(0.5 + pos * 0.1, 0.95)
    if neg > pos:
        return "negative", max(-0.5 - neg * 0.1, -0.95)
    return "neutral", 0.0
