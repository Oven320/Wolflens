from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


PHASE_ORDER = {"night": 0, "day": 1}


@dataclass
class PhaseCursor:
    round_id: int = 0
    phase: str = "night"
    seen_day: bool = False
    opening_night_mapped: bool = False


_CN_NUM = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
    "首": 1,
}

_NIGHT_TOKENS = ("夜里", "夜晚", "晚上", "夜间", "当晚", "入夜", "守护", "查验", "验人", "狼刀", "刀死", "女巫", "毒死", "救")
_DAY_TOKENS = ("白天", "发言", "投票", "放逐", "被投出", "公投出局", "遗言", "自爆", "开枪", "归票", "表水", "跳预言家")


def canonical_phase_id(round_id: int, phase: str) -> str:
    return f"{'N' if phase == 'night' else 'D'}{round_id}"


def phase_label(round_id: int, phase: str) -> str:
    number = {0: "零", 1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六"}.get(round_id, str(round_id))
    return f"第{number}{'夜' if phase == 'night' else '天'}"


def sort_phase_key(phase: dict) -> tuple[int, int, str]:
    round_id = int(phase.get("round", 0) or 0)
    phase_name = str(phase.get("phase") or "night")
    if round_id == 0 and phase_name == "night":
        return (0, 0, phase_name)
    return (round_id, 1 if phase_name == "day" else 2, phase_name)


def normalize_line_phase(line: str, cursor: PhaseCursor) -> PhaseCursor:
    explicit = _explicit_phase_marker(line)
    if explicit:
        raw_round, raw_phase = explicit
        if raw_phase == "night" and not cursor.seen_day and not cursor.opening_night_mapped:
            cursor.round_id = 0
            cursor.phase = "night"
            cursor.opening_night_mapped = True
            return cursor
        cursor.round_id = max(1, raw_round) if raw_phase == "day" else max(0, raw_round)
        cursor.phase = raw_phase
        if raw_phase == "day":
            cursor.seen_day = True
        return cursor

    inferred = infer_event_bucket(line, cursor)
    if inferred == "night":
        if cursor.phase == "day":
            cursor.phase = "night"
        elif not cursor.seen_day:
            cursor.round_id = 0
            cursor.phase = "night"
        return cursor
    if inferred == "day":
        if cursor.phase == "night":
            cursor.round_id = 1 if cursor.round_id == 0 and not cursor.seen_day else cursor.round_id + 1
        cursor.phase = "day"
        cursor.seen_day = True
    return cursor


def infer_event_bucket(line: str, cursor: PhaseCursor | None = None) -> str | None:
    text = line.strip()
    if not text:
        return None
    if any(token in text for token in ("白狼王", "自爆", "猎人", "开枪", "投票", "放逐", "被投出", "公投出局", "遗言")):
        return "day"
    if any(token in text for token in ("夜里", "夜晚", "晚上", "夜间", "当晚", "狼刀", "刀口", "守护", "守了", "查验", "验人")):
        return "night"
    if "女巫" in text and any(token in text for token in ("毒", "救", "银水")):
        return "night"
    if re.match(r"^P\d+\s*[:：]", text) or any(token in text for token in _DAY_TOKENS):
        return "day"
    if any(token in text for token in _NIGHT_TOKENS):
        return "night"
    return None


def detect_canonical_phases(text: str, events: Iterable[object] | None = None) -> list[dict]:
    cursor = PhaseCursor()
    observed: set[tuple[int, str]] = {(0, "night")}
    for raw_line in [line.strip() for line in text.splitlines() if line.strip()]:
        cursor = normalize_line_phase(raw_line, cursor)
        observed.add((cursor.round_id, cursor.phase))
    for event in events or []:
        round_id = int(getattr(event, "round_id", 0) or 0)
        phase = str(getattr(event, "phase", "night") or "night")
        if phase in {"speech", "vote", "claim", "system"}:
            observed.add((round_id, "day" if round_id else "night"))
        elif phase == "death":
            metadata = getattr(event, "metadata", {}) or {}
            observed.add((round_id, "night" if metadata.get("display_phase") == "night" else "day"))
        elif phase == "night":
            observed.add((round_id, "night"))
    max_round = max((round_id for round_id, _ in observed), default=0)
    last_key = max(observed, key=lambda item: sort_phase_key({"round": item[0], "phase": item[1]}))
    phases: list[dict] = [{"round": 0, "phase": "night", "label": phase_label(0, "night"), "phase_id": "N0"}]
    for round_id in range(1, max_round + 1):
        phases.append({"round": round_id, "phase": "day", "label": phase_label(round_id, "day"), "phase_id": f"D{round_id}"})
        if round_id < last_key[0] or (round_id, "night") in observed or last_key == (round_id, "night"):
            phases.append({"round": round_id, "phase": "night", "label": phase_label(round_id, "night"), "phase_id": f"N{round_id}"})
    return phases


def _explicit_phase_marker(line: str) -> tuple[int, str] | None:
    patterns = [
        (r"第\s*([0-9零〇一二三四五六七八九十首]+)\s*天", "day"),
        (r"第\s*([0-9零〇一二三四五六七八九十首]+)\s*(?:夜|晚)", "night"),
        (r"([Dd])\s*(\d+)", "day"),
        (r"([Nn])\s*(\d+)", "night"),
        (r"[Dd]ay\s*(\d+)", "day"),
        (r"[Nn]ight\s*(\d+)", "night"),
    ]
    for pattern, phase in patterns:
        match = re.search(pattern, line)
        if not match:
            continue
        value = match.group(2) if pattern.startswith("([") else match.group(1)
        return _parse_number(value), phase
    return None


def _parse_number(value: str) -> int:
    value = str(value).strip()
    if value.isdigit():
        return int(value)
    if value == "十":
        return 10
    if value.startswith("十") and len(value) == 2:
        return 10 + _CN_NUM.get(value[1], 0)
    if value.endswith("十") and len(value) == 2:
        return _CN_NUM.get(value[0], 0) * 10
    if "十" in value and len(value) == 3:
        return _CN_NUM.get(value[0], 0) * 10 + _CN_NUM.get(value[2], 0)
    return _CN_NUM.get(value, 0)
