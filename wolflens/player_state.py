from __future__ import annotations

import re
from typing import Any

from .phase_normalizer import canonical_phase_id


DEATH_LABELS = {
    "day_exile": "放逐",
    "voted_out": "投出",
    "exiled": "放逐",
    "night_kill": "夜死",
    "shot": "枪杀",
    "hunter_shot": "枪杀",
    "wolf_king_explode": "自爆",
    "wolf_king_take": "带走",
    "poison": "毒死",
    "other": "出局",
}

_PLAYER_PATTERN = re.compile(r"P\d+", re.I)
_NIGHT_TOKENS = ("夜里", "夜晚", "晚上", "夜间", "入夜", "night")
_DAY_EXILE_TOKENS = ("白天被投出", "公投出局", "投票出局", "被投出", "放逐", "出局")


def get_death_records(event: Any) -> list[dict[str, Any]]:
    """Return normalized public death records for one event.

    Historical events only carried ``phase=death`` and one target. Newer
    parser events may carry ``metadata.death_records`` so multi-death skills
    stay traceable without changing the core event schema in one large step.
    """
    if getattr(event, "phase", "") != "death":
        return []

    metadata = getattr(event, "metadata", {}) or {}
    explicit = metadata.get("death_records")
    if isinstance(explicit, list):
        records = [
            _normalize_record(event, item)
            for item in explicit
            if isinstance(item, dict) and item.get("player")
        ]
        if records:
            return _dedupe_records(records)

    text = str(getattr(event, "content", "") or "")
    actor = _normalize_player(getattr(event, "actor", None))
    target = _normalize_player(getattr(event, "target", None))
    text_players = [_normalize_player(player) for player in _PLAYER_PATTERN.findall(text)]

    if "白狼王" in text or "自爆带走" in text:
        taken = _player_after_token(text, "带走") or target
        records: list[dict[str, Any]] = []
        if actor:
            records.append(_record(event, actor, "wolf_king_explode", "自爆"))
        if taken:
            records.append(_record(event, taken, "wolf_king_take"))
        return _dedupe_records(records)

    if "开枪" in text or "枪杀" in text or "猎人" in text:
        shot = _player_after_token(text, "带走") or _player_after_token(text, "枪杀") or target
        return [_record(event, shot, "shot")] if shot else []

    if "毒死" in text or "毒了" in text or ("女巫" in text and "毒" in text):
        poisoned = _player_after_token(text, "毒死") or _player_after_token(text, "毒") or target
        return [_record(event, poisoned, "poison")] if poisoned else []

    player = target or (text_players[0] if text_players else actor)
    if not player:
        return []
    if any(token in text for token in _DAY_EXILE_TOKENS):
        return [_record(event, player, "day_exile")]
    return [_record(event, player, "night_kill")]


def death_display_phase(event: Any) -> str:
    """Choose the public day/night canvas for a death event."""
    metadata = getattr(event, "metadata", {}) or {}
    explicit = metadata.get("display_phase")
    if explicit in {"day", "night"}:
        return str(explicit)
    text = str(getattr(event, "content", "") or "").lower()
    if any(token in text for token in _NIGHT_TOKENS):
        return "night"
    death_types = {record["death_type"] for record in get_death_records(event)}
    if death_types & {"day_exile", "voted_out", "exiled", "shot", "hunter_shot", "wolf_king_take"}:
        return "day"
    return "night"


def compute_player_state_by_phase(
    events: list[Any],
    players: list[str],
    phase_id: str | None = None,
    infer_day_exile_from_votes: bool = True,
) -> dict[str, Any]:
    """Compute alive/dead state from the already-visible public event slice."""
    death_records: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    day_exiles_by_round: dict[str, str] = {}
    vote_events_by_round: dict[str, list[Any]] = {}

    for event in events:
        if not getattr(event, "public", True):
            continue
        if getattr(event, "phase", "") == "vote":
            vote_events_by_round.setdefault(str(getattr(event, "round_id", 0)), []).append(event)
        for record in get_death_records(event):
            player = record["player"]
            if player not in players:
                warnings.append(f"{player} 不在当前玩家列表中。")
            if record.get("death_type") in {"day_exile", "voted_out", "exiled"}:
                round_id = str(record.get("round_id") or getattr(event, "round_id", 0))
                existing = day_exiles_by_round.get(round_id)
                if existing and existing != player:
                    warnings.append(f"R{round_id} 出现多个白天放逐候选：{existing}、{player}；仅保留第一个明确出局。")
                    continue
                day_exiles_by_round[round_id] = player
            death_records.setdefault(player, record)

    if infer_day_exile_from_votes:
        for round_id, vote_events in vote_events_by_round.items():
            if round_id in day_exiles_by_round:
                continue
            inferred = _infer_single_exile_from_votes(vote_events)
            if inferred.get("warning"):
                warnings.append(str(inferred["warning"]))
                continue
            player = inferred.get("player")
            if not player:
                continue
            record = _record(inferred["event"], str(player), "day_exile", "放逐(票型推定)")
            record["inferred_from_votes"] = True
            if player not in players:
                warnings.append(f"{player} 不在当前玩家列表中。")
            death_records.setdefault(str(player), record)
            day_exiles_by_round[round_id] = str(player)

    dead_players = list(death_records)
    alive_players = [player for player in players if player not in death_records]
    return {
        "phase_id": phase_id,
        "alive_players": alive_players,
        "dead_players": dead_players,
        "death_records": death_records,
        "warnings": warnings,
    }


def _record(event: Any, player: str, death_type: str, label: str | None = None) -> dict[str, Any]:
    normalized_type = death_type if death_type in DEATH_LABELS else "other"
    metadata = getattr(event, "metadata", {}) or {}
    phase_id = metadata.get("phase_id") or canonical_phase_id(
        int(getattr(event, "round_id", 0) or 0),
        death_display_phase_hint(normalized_type),
    )
    return {
        "player": _normalize_player(player),
        "phase_id": str(phase_id),
        "round_id": str(getattr(event, "round_id", 0)),
        "death_type": normalized_type,
        "source_event_id": str(getattr(event, "event_id", "")),
        "event_id": str(getattr(event, "event_id", "")),
        "label": label or DEATH_LABELS[normalized_type],
    }


def _normalize_record(event: Any, raw: dict[str, Any]) -> dict[str, Any]:
    death_type = str(raw.get("death_type") or "other")
    return _record(event, str(raw["player"]), death_type, str(raw.get("label") or "") or None)


def _dedupe_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    deduped: dict[str, dict[str, Any]] = {}
    for record in records:
        player = record.get("player")
        if player:
            deduped.setdefault(str(player), record)
    return list(deduped.values())


def _normalize_player(player: Any) -> str:
    value = str(player or "")
    return value.upper() if re.fullmatch(r"P\d+", value, re.I) else value


def _player_after_token(text: str, token: str) -> str | None:
    match = re.search(re.escape(token) + r"\s*(P\d+)", text, re.I)
    return _normalize_player(match.group(1)) if match else None


def death_display_phase_hint(death_type: str) -> str:
    return "day" if death_type in {"day_exile", "voted_out", "exiled", "shot", "hunter_shot", "wolf_king_explode", "wolf_king_take"} else "night"


def _infer_single_exile_from_votes(vote_events: list[Any]) -> dict[str, Any]:
    tallies: dict[str, int] = {}
    first_event_by_target: dict[str, Any] = {}
    for event in vote_events:
        target = _normalize_player(getattr(event, "target", None))
        actor = _normalize_player(getattr(event, "actor", None))
        if not target or not actor:
            continue
        tallies[target] = tallies.get(target, 0) + 1
        first_event_by_target.setdefault(target, event)
    if not tallies:
        return {}
    max_votes = max(tallies.values())
    leaders = [target for target, count in tallies.items() if count == max_votes]
    round_id = str(getattr(vote_events[0], "round_id", 0))
    if len(leaders) != 1:
        return {"warning": f"R{round_id} 票型平票或不唯一，未推定白天放逐。"}
    leader = leaders[0]
    return {"player": leader, "event": first_event_by_target[leader]}
