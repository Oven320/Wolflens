from __future__ import annotations

import re

from .schema import Language, NormalizedInput


class InputNormalizer:
    """Clean user input, detect language, and preserve original text."""

    def normalize(self, text: str, preferred_language: Language | None = None) -> NormalizedInput:
        raw_text = text or ""
        normalized = raw_text.strip()
        normalized = re.sub(r"\r\n?", "\n", normalized)
        normalized = re.sub(r"[ \t]+", " ", normalized)
        language = preferred_language or self.detect_language(normalized)
        aliases = {player: player for player in sorted(set(re.findall(r"\bP\d+\b", normalized, flags=re.I)))}
        return NormalizedInput(
            raw_text=raw_text,
            normalized_text=normalized,
            detected_language=language,
            player_aliases=aliases,
            notes=[] if normalized else ["empty_input"],
        )

    def detect_language(self, text: str) -> Language:
        chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
        latin_words = len(re.findall(r"\b[a-zA-Z]{3,}\b", text))
        return "zh" if chinese_chars >= max(2, latin_words // 2) else "en"
