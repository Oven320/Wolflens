from __future__ import annotations

import re
from typing import Any


_FAKE_PLAYER_TOKENS = (
    "第1天",
    "第2天",
    "第3天",
    "第一天",
    "第二天",
    "第三天",
    "补充",
    "直接表水",
    "表水",
    "遗言",
    "投票时",
    "归票",
    "今天",
    "自己",
    "票",
    "号票",
)


def is_valid_player_label(value: Any) -> bool:
    text = str(value or "").strip()
    if not text:
        return False
    if re.fullmatch(r"P\d+", text, re.I):
        return True
    if any(token in text for token in _FAKE_PLAYER_TOKENS):
        return False
    if re.search(r"第\s*[0-9零一二三四五六七八九十]+\s*[天夜晚轮号]", text):
        return False
    if re.fullmatch(r"(?:今天|自己|票|号票|第?[0-9零一二三四五六七八九十]+号)", text):
        return False
    if len(text) > 12:
        return False
    return True


def get_authoritative_players(
    config: Any | None = None,
    events: list[Any] | None = None,
    player_count: int | None = None,
    board_player_count: int | None = None,
) -> dict[str, Any]:
    warnings: list[str] = []
    configured = [str(player).strip() for player in getattr(config, "players", []) or []]
    valid_configured = [player for player in configured if is_valid_player_label(player)]
    dropped = [player for player in configured if player and player not in valid_configured]
    if dropped:
        warnings.append("已忽略非玩家标签：" + "、".join(dropped))

    target_count = player_count or board_player_count or 0
    if valid_configured and not _configured_exceeds_count(valid_configured, target_count):
        players = list(dict.fromkeys(valid_configured))
        source = "explicit_players"
        if target_count and len(players) < target_count and _all_numbered(players):
            players = _numbered_players(target_count)
            source = "explicit_count"
        elif target_count and len(players) < target_count:
            players = _pad_numbered(players, target_count)
        return {"players": players[:target_count] if target_count else players, "player_count": target_count or len(players), "source": source, "warnings": warnings}

    if target_count:
        return {"players": _numbered_players(target_count), "player_count": target_count, "source": "explicit_count", "warnings": warnings}

    inferred = _infer_numbered_players(events or [])
    if inferred:
        return {"players": inferred, "player_count": len(inferred), "source": "inferred", "warnings": warnings}

    return {"players": _numbered_players(6), "player_count": 6, "source": "fallback_default", "warnings": warnings}


def _configured_exceeds_count(players: list[str], count: int) -> bool:
    if not count or not _all_numbered(players):
        return False
    return max(int(player[1:]) for player in players) > count


def _all_numbered(players: list[str]) -> bool:
    return all(re.fullmatch(r"P\d+", player, re.I) for player in players)


def _numbered_players(count: int) -> list[str]:
    return [f"P{i}" for i in range(1, max(0, int(count)) + 1)]


def _pad_numbered(players: list[str], count: int) -> list[str]:
    padded = list(players)
    existing = set(padded)
    for index in range(1, count + 1):
        candidate = f"P{index}"
        if candidate not in existing:
            padded.append(candidate)
            existing.add(candidate)
        if len(padded) >= count:
            break
    return padded[:count]


def _infer_numbered_players(events: list[Any]) -> list[str]:
    found: set[str] = set()
    for event in events:
        for value in (getattr(event, "actor", None), getattr(event, "target", None), getattr(event, "content", "")):
            for player in re.findall(r"\bP\d+\b", str(value or ""), re.I):
                found.add(player.upper())
    return sorted(found, key=lambda player: int(player[1:]))
