import logging
from typing import Any

from pipeline.singleton import SingletonMeta

logger = logging.getLogger(__name__)


class EntityExtractor(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._nlp = None
        self._load_error: str | None = None

    def _ensure_loaded(self) -> bool:
        if self._nlp is not None:
            return True
        if self._load_error is not None:
            return False
        try:
            import spacy

            try:
                self._nlp = spacy.load("xx_ent_wiki_sm")
            except OSError:
                from spacy.cli import download

                download("xx_ent_wiki_sm")
                self._nlp = spacy.load("xx_ent_wiki_sm")
            logger.info("spaCy multilingual NER model loaded")
            return True
        except Exception as exc:
            self._load_error = str(exc)
            logger.warning("Failed to load spaCy model: %s", exc)
            return False

    def extract(self, text: str) -> list[dict[str, str]]:
        if not text or not text.strip():
            return []
        if not self._ensure_loaded():
            return []
        try:
            doc = self._nlp(text[:10000])
            entities: list[dict[str, str]] = []
            seen: set[str] = set()
            for ent in doc.ents:
                key = f"{ent.text}:{ent.label_}"
                if key not in seen:
                    seen.add(key)
                    entities.append({"text": ent.text, "label": ent.label_})
            return entities[:20]
        except Exception as exc:
            logger.warning("Entity extraction failed: %s", exc)
            return []
