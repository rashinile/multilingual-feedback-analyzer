import json
import logging
from dataclasses import dataclass, field

from pipeline.entity_extractor import EntityExtractor
from pipeline.keyword_extractor import KeywordExtractor
from pipeline.language_detector import detect_language
from pipeline.sentiment_analyzer import SentimentAnalyzer
from pipeline.topic_modeler import TopicModeler, infer_topic_from_keywords

logger = logging.getLogger(__name__)


@dataclass
class AnalysisResult:
    text: str
    language_code: str = "unknown"
    language_name: str = "Unknown"
    sentiment: str = "neutral"
    sentiment_score: float = 0.0
    topic: str = "general"
    keywords: list[str] = field(default_factory=list)
    entities: list[dict[str, str]] = field(default_factory=list)
    source: str | None = None
    error: str | None = None

    def keywords_json(self) -> str:
        return json.dumps(self.keywords, ensure_ascii=False)

    def entities_json(self) -> str:
        return json.dumps(self.entities, ensure_ascii=False)


def analyze_single(text: str, source: str | None = None) -> AnalysisResult:
    result = AnalysisResult(text=text, source=source)
    if not text or not text.strip():
        result.error = "Empty text"
        return result

    try:
        code, name = detect_language(text)
        result.language_code = code
        result.language_name = name
    except Exception as exc:
        logger.warning("Language detection error: %s", exc)

    try:
        sentiment, score = SentimentAnalyzer().analyze(text)
        result.sentiment = sentiment
        result.sentiment_score = score
    except Exception as exc:
        logger.warning("Sentiment error: %s", exc)

    try:
        result.keywords = KeywordExtractor().extract(text)
    except Exception as exc:
        logger.warning("Keyword error: %s", exc)

    try:
        result.entities = EntityExtractor().extract(text)
    except Exception as exc:
        logger.warning("Entity error: %s", exc)

    try:
        result.topic = TopicModeler().transform_single(text)
    except Exception as exc:
        logger.warning("Topic error: %s", exc)
        result.topic = infer_topic_from_keywords(text)

    return result


def analyze_batch(
    texts: list[str],
    sources: list[str | None] | None = None,
) -> list[AnalysisResult]:
    if sources is None:
        sources = [None] * len(texts)

    results: list[AnalysisResult] = []
    valid_indices: list[int] = []
    valid_texts: list[str] = []

    for i, text in enumerate(texts):
        src = sources[i] if i < len(sources) else None
        if not text or not str(text).strip():
            r = AnalysisResult(text=str(text or ""), source=src, error="Empty text")
            results.append(r)
            continue
        valid_indices.append(len(results))
        valid_texts.append(str(text).strip())
        results.append(AnalysisResult(text=str(text).strip(), source=src))

    topics: list[str] = []
    if valid_texts:
        try:
            topics = TopicModeler().fit_transform(valid_texts)
        except Exception as exc:
            logger.warning("Batch topic modeling failed: %s", exc)
            topics = [infer_topic_from_keywords(t) for t in valid_texts]

    topic_idx = 0
    for i, result in enumerate(results):
        if result.error:
            continue
        try:
            code, name = detect_language(result.text)
            result.language_code = code
            result.language_name = name
        except Exception as exc:
            logger.warning("Language detection error: %s", exc)

        try:
            sentiment, score = SentimentAnalyzer().analyze(result.text)
            result.sentiment = sentiment
            result.sentiment_score = score
        except Exception as exc:
            logger.warning("Sentiment error: %s", exc)

        try:
            result.keywords = KeywordExtractor().extract(result.text)
        except Exception as exc:
            logger.warning("Keyword error: %s", exc)

        try:
            result.entities = EntityExtractor().extract(result.text)
        except Exception as exc:
            logger.warning("Entity error: %s", exc)

        if topic_idx < len(topics):
            result.topic = topics[topic_idx]
            topic_idx += 1
        else:
            result.topic = infer_topic_from_keywords(result.text)

    return results
