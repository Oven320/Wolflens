from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Any


def template_score(texts: list[str]) -> float:
    markers = ["现象：", "分析：", "建议：", "收益是", "风险在于", "这轮要重点听"]
    if not texts:
        return 0.0
    hits = sum(sum(text.count(marker) for marker in markers) for text in texts)
    return min(1.0, hits / max(1, len(texts)))


def diversity_score(texts: list[str]) -> float:
    if len(texts) < 2:
        return 1.0
    sims = []
    normalized = [_normalize(text) for text in texts]
    for idx, left in enumerate(normalized):
        for right in normalized[idx + 1 :]:
            sims.append(SequenceMatcher(None, left, right).ratio())
    return max(0.0, 1.0 - (sum(sims) / len(sims)))


def evidence_preservation_rate(before: dict[str, list[str]], after: dict[str, list[str]]) -> float:
    if not before:
        return 1.0
    kept = 0
    total = 0
    for key, ids in before.items():
        expected = set(ids)
        observed = set(after.get(key, []))
        total += len(expected)
        kept += len(expected & observed)
    return kept / total if total else 1.0


def preference_hit_rate(trace: dict[str, Any]) -> float:
    used = trace.get("card_ids_used") or []
    return 1.0 if used else 0.0


def overfit_warning_count(critic_reports: list[dict[str, Any]]) -> int:
    keys = ["semantic_duplicate", "repeated_opening", "focus_type_overused", "missing_player_specific_action"]
    return sum(1 for report in critic_reports if any(report.get(key) for key in keys))


def _normalize(text: str) -> str:
    text = re.sub(r"P\d+", "P", text or "")
    text = re.sub(r"\d+", "N", text)
    return re.sub(r"[，。；：、？！\s\"“”‘’'（）()《》<>]", "", text)
