from langdetect import DetectorFactory, LangDetectException, detect_langs

DetectorFactory.seed = 0

LANGUAGE_NAMES = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "ja": "Japanese",
    "zh-cn": "Chinese",
    "zh-tw": "Chinese",
    "ar": "Arabic",
    "hi": "Hindi",
    "ko": "Korean",
    "nl": "Dutch",
    "pl": "Polish",
    "tr": "Turkish",
    "sv": "Swedish",
    "da": "Danish",
    "fi": "Finnish",
    "no": "Norwegian",
    "el": "Greek",
    "he": "Hebrew",
    "th": "Thai",
    "vi": "Vietnamese",
    "id": "Indonesian",
    "ms": "Malay",
    "uk": "Ukrainian",
    "cs": "Czech",
    "ro": "Romanian",
    "hu": "Hungarian",
}


def detect_language(text: str) -> tuple[str, str]:
    try:
        if not text or not text.strip():
            return "unknown", "Unknown"
        langs = detect_langs(text)
        if not langs:
            return "unknown", "Unknown"
        best = langs[0]
        code = best.lang.lower()
        name = LANGUAGE_NAMES.get(code, code.upper())
        return code, name
    except LangDetectException:
        return "unknown", "Unknown"
    except Exception:
        return "unknown", "Unknown"
