import logging
import re
from typing import Any

from pipeline.singleton import SingletonMeta

logger = logging.getLogger(__name__)


class KeywordExtractor(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._model = None
        self._load_error: str | None = None

    def _ensure_loaded(self) -> bool:
        if self._model is not None:
            return True
        if self._load_error is not None:
            return False
        try:
            from keybert import KeyBERT
            from sentence_transformers import SentenceTransformer

            embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
            self._model = KeyBERT(model=embedder)
            logger.info("KeyBERT model loaded successfully")
            return True
        except Exception as exc:
            self._load_error = str(exc)
            logger.warning("Failed to load KeyBERT: %s", exc)
            return False

    def extract(self, text: str, top_n: int = 5) -> list[str]:
        if not text or not text.strip():
            return []
        if self._ensure_loaded():
            try:
                keywords: list[tuple[str, float]] = self._model.extract_keywords(
                    text,
                    keyphrase_ngram_range=(1, 2),
                    stop_words="multilingual",
                    top_n=top_n,
                    use_mmr=True,
                    diversity=0.5,
                )
                return [kw for kw, _ in keywords if kw]
            except Exception as exc:
                logger.warning("KeyBERT extraction failed: %s", exc)
        return _fallback_keywords(text, top_n)


def _fallback_keywords(text: str, top_n: int) -> list[str]:
    words = re.findall(r"[\w\u0080-\uFFFF]{3,}", text.lower())
    stop = {
        "the",
        "and",
        "for",
        "that",
        "this",
        "with",
        "was",
        "are",
        "but",
        "not",
        "you",
        "all",
        "can",
        "had",
        "her",
        "his",
        "have",
        "from",
        "they",
        "been",
        "has",
        "more",
        "very",
        "just",
        "about",
        "que",
        "les",
        "des",
        "une",
        "pour",
        "dans",
        "und",
        "die",
        "der",
        "das",
    }
    filtered = [w for w in words if w not in stop and len(w) >= 3]
    freq: dict[str, int] = {}
    for w in filtered:
        freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda x: (-x[1], -len(x[0])))
    return [w for w, _ in ranked[:top_n]]
