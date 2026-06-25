import logging
import re
from typing import Any

from pipeline.singleton import SingletonMeta

logger = logging.getLogger(__name__)

TOPIC_KEYWORDS: dict[str, list[str]] = {
    "customer service": [
        "service",
        "support",
        "staff",
        "agent",
        "help",
        "atendimento",
        "servicio",
        "kundendienst",
    ],
    "product quality": ["quality", "product", "material", "build", "calidad", "qualité"],
    "shipping": ["shipping", "delivery", "ship", "arrived", "logistics", "livraison", "envío"],
    "pricing": ["price", "cost", "expensive", "cheap", "prix", "precio", "preis"],
    "mobile app": ["app", "application", "mobile", "phone", "aplicación", "appli"],
    "user interface": ["interface", "ui", "design", "navigation", "screen"],
    "software bugs": ["bug", "crash", "error", "freeze", "broken", "blocca", "bloc"],
    "battery life": ["battery", "charge", "power", "hours"],
    "payment": ["payment", "refund", "billing", "invoice", "pago", "paiement"],
}


class TopicModeler(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._bertopic = None
        self._embedding_model = None
        self._fitted = False
        self._topic_map: dict[int, str] = {}
        self._load_error: str | None = None

    def _ensure_embedding(self) -> bool:
        if self._embedding_model is not None:
            return True
        if self._load_error is not None:
            return False
        try:
            from sentence_transformers import SentenceTransformer

            self._embedding_model = SentenceTransformer(
                "paraphrase-multilingual-MiniLM-L12-v2"
            )
            return True
        except Exception as exc:
            self._load_error = str(exc)
            logger.warning("Failed to load embedding model for topics: %s", exc)
            return False

    def _ensure_bertopic(self) -> bool:
        if self._bertopic is not None:
            return True
        if not self._ensure_embedding():
            return False
        try:
            from bertopic import BERTopic
            from umap import UMAP

            umap_model = UMAP(n_neighbors=5, n_components=5, min_dist=0.0, metric="cosine")
            self._bertopic = BERTopic(
                embedding_model=self._embedding_model,
                umap_model=umap_model,
                min_topic_size=2,
                verbose=False,
                calculate_probabilities=False,
            )
            return True
        except Exception as exc:
            logger.warning("Failed to initialize BERTopic: %s", exc)
            return False

    def fit_transform(self, texts: list[str]) -> list[str]:
        valid = [t.strip() for t in texts if t and t.strip()]
        if len(valid) < 3:
            return [infer_topic_from_keywords(t) for t in texts]

        if not self._ensure_bertopic():
            return [infer_topic_from_keywords(t) for t in texts]

        try:
            topics, _ = self._bertopic.fit_transform(valid)
            self._fitted = True
            topic_info = self._bertopic.get_topic_info()
            self._topic_map = {}
            for _, row in topic_info.iterrows():
                tid = int(row["Topic"])
                if tid == -1:
                    self._topic_map[tid] = "general"
                else:
                    words = self._bertopic.get_topic(tid)
                    if words:
                        label = "_".join([w for w, _ in words[:3]])
                        self._topic_map[tid] = label.replace(" ", "_")[:64]
                    else:
                        self._topic_map[tid] = f"topic_{tid}"

            result: list[str] = []
            valid_idx = 0
            for t in texts:
                if not t or not t.strip():
                    result.append("general")
                    continue
                tid = topics[valid_idx]
                valid_idx += 1
                result.append(self._topic_map.get(tid, infer_topic_from_keywords(t)))
            return result
        except Exception as exc:
            logger.warning("BERTopic fit failed: %s", exc)
            return [infer_topic_from_keywords(t) for t in texts]

    def transform_single(self, text: str) -> str:
        if self._fitted and self._bertopic is not None:
            try:
                topics, _ = self._bertopic.transform([text])
                tid = topics[0]
                return self._topic_map.get(tid, infer_topic_from_keywords(text))
            except Exception:
                pass
        return infer_topic_from_keywords(text)


def infer_topic_from_keywords(text: str) -> str:
    lower = text.lower()
    best_topic = "general"
    best_score = 0
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in lower)
        if score > best_score:
            best_score = score
            best_topic = topic
    if best_score == 0:
        tokens = re.findall(r"[\w\u0080-\uFFFF]{4,}", lower)
        if tokens:
            return tokens[0][:32]
    return best_topic
