from __future__ import annotations

import json
import hashlib
import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from .player_memory_profile import rebuild_profiles_from_games

STORE_VERSION = 1
MEMORY_VERSION = "wolflens_memory_v1"
DEFAULT_MEMORY_STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "memory_store.json"
DEFAULT_MEMORY_DIR = Path(__file__).resolve().parent.parent / "data" / "memory"
VisibilityScope = Literal["visible_events", "all_events"]


class DuplicateMemoryError(ValueError):
    """Raised when a game with the same id or content hash already exists."""

    def __init__(self, message: str, existing_game_id: str) -> None:
        super().__init__(message)
        self.existing_game_id = existing_game_id


def _empty_store() -> dict[str, Any]:
    return {"version": STORE_VERSION, "games": [], "players": {}}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _memory_paths(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, Path]:
    root = Path(memory_dir)
    return {
        "root": root,
        "games": root / "games",
        "profiles": root / "player_profiles",
        "index": root / "memory_index.json",
    }


def _ensure_memory_dirs(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, Path]:
    paths = _memory_paths(memory_dir)
    paths["games"].mkdir(parents=True, exist_ok=True)
    paths["profiles"].mkdir(parents=True, exist_ok=True)
    return paths


def _safe_name(value: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff._-]+", "_", value.strip())
    return cleaned[:80] or "unknown"


def _read_json(path: Path, fallback: Any) -> Any:
    if not path.exists():
        return fallback
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid memory json: {path}") from exc


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f"{path.suffix}.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def _model_dump(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, dict):
        return {str(key): _model_dump(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_model_dump(item) for item in value]
    return value


def _stable_json(value: Any) -> str:
    return json.dumps(_model_dump(value), ensure_ascii=False, sort_keys=True, default=str)


def _content_hash(payload: Mapping[str, Any]) -> str:
    comparable = {
        "raw_input_text": payload.get("raw_input_text", ""),
        "events": payload.get("events", []),
        "players": payload.get("players", []),
        "final_report": payload.get("final_report", {}),
        "selected_player": payload.get("selected_player", ""),
    }
    return hashlib.sha256(_stable_json(comparable).encode("utf-8")).hexdigest()


def _event_dicts(events: Sequence[Any] | None) -> list[dict[str, Any]]:
    return [dict(_model_dump(event)) for event in events or []]


def _classify_events(events: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    votes: list[dict[str, Any]] = []
    deaths: list[dict[str, Any]] = []
    sheriff_events: list[dict[str, Any]] = []
    for event in events:
        phase_text = " ".join(
            str(event.get(key, ""))
            for key in ("phase", "content", "actor", "target")
        ).lower()
        if any(token in phase_text for token in ("vote", "投票", "归票", "放逐", "exile")):
            votes.append(event)
        if any(token in phase_text for token in ("death", "dead", "死亡", "夜死", "刀")):
            deaths.append(event)
        if any(token in phase_text for token in ("sheriff", "警长", "警徽")):
            sheriff_events.append(event)
    return {"votes": votes, "deaths": deaths, "sheriff_events": sheriff_events}


def _summarize_phases(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summaries: dict[str, list[str]] = {}
    for event in events:
        phase_id = str(event.get("phase") or event.get("phase_id") or f"round-{event.get('round_id', 0)}")
        summaries.setdefault(phase_id, [])
        content = str(event.get("content") or "").strip()
        if content:
            summaries[phase_id].append(content)
    return [
        {
            "phase_id": phase_id,
            "summary": "；".join(items[:3]),
            "event_count": len(items),
        }
        for phase_id, items in summaries.items()
    ]


def _strict_seer_claimants(events: list[dict[str, Any]]) -> list[str]:
    claimants: list[str] = []
    for event in events:
        actor = str(event.get("actor") or "")
        if not actor:
            continue
        content = str(event.get("content") or "")
        patterns = (
            rf"{re.escape(actor)}\s*(跳|上警跳|上警对跳|对跳|自称|说自己是|认)\s*预言家",
            rf"{re.escape(actor)}.{{0,8}}真预言家",
            r"(我|本人)\s*(跳|对跳|自称|是|认)\s*预言家",
            r"(我|本人).{0,8}真预言家",
            r"claim(?:ed|s)?\s+seer",
        )
        if any(re.search(pattern, content, flags=re.IGNORECASE) for pattern in patterns) and actor not in claimants:
            claimants.append(actor)
    return claimants


def _focus_players(events: list[dict[str, Any]], exclude: set[str]) -> list[str]:
    counts: dict[str, int] = {}
    for event in events:
        for key in ("actor", "target"):
            player = str(event.get(key) or "")
            if player and player not in exclude:
                counts[player] = counts.get(player, 0) + 1
    return [player for player, _ in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:4]]


def _one_line_game_summary(events: list[dict[str, Any]], fallback: str = "") -> str:
    claimants = _strict_seer_claimants(events)
    focus = _focus_players(events, set(claimants))
    if len(claimants) >= 2:
        first = " 和 ".join(claimants[:2]) + " 对跳预言家"
        if len(claimants) > 2:
            first += f"，另有 {', '.join(claimants[2:])} 涉及预言家声明"
        if focus:
            return f"{first}，{ '、'.join(focus[:3]) } 成为后续焦点。"
        return first + "。"
    if len(claimants) == 1:
        if focus:
            return f"{claimants[0]} 明确跳预言家，{ '、'.join(focus[:3]) } 成为后续焦点。"
        return f"{claimants[0]} 明确跳预言家，后续围绕其声明展开。"
    if focus:
        return f"本局主要围绕 { '、'.join(focus[:4]) } 的发言、票型和出局顺序展开。"
    return fallback or "本地保存的 WolfLens 复盘。"


def _first_nonempty(*values: Any) -> str:
    for value in values:
        text = str(value or "").strip()
        if text:
            return text
    return ""


def _report_payload(result: Any) -> dict[str, Any]:
    if result is None:
        return {}
    payload: dict[str, Any] = {}
    for key in ("compact_report", "detailed_report", "human_report", "report", "styled_outputs"):
        payload[key] = _model_dump(getattr(result, key, None))
    return payload


def _advice_payload(result: Any, selected_player: str = "") -> dict[str, Any]:
    player_advices = _model_dump(getattr(result, "player_advices", {}) if result is not None else {})
    advice = player_advices.get(selected_player) if isinstance(player_advices, dict) else None
    if advice is None and isinstance(player_advices, dict):
        advice = player_advices.get(selected_player.upper())
    return advice or {}


def _review_summary_payload(result: Any) -> dict[str, Any]:
    compact = _model_dump(getattr(result, "compact_report", None) if result is not None else None)
    if not isinstance(compact, dict):
        return {}
    return {
        "headline": compact.get("headline", ""),
        "key_takeaways": compact.get("key_takeaways", []),
        "confidence_note": compact.get("confidence_note", ""),
    }


def _quality_flags(record: Mapping[str, Any]) -> list[str]:
    flags: list[str] = []
    for key in (
        "raw_input_text",
        "events",
        "selected_player_advice",
        "good_faction_advice",
        "wolf_faction_advice",
        "review_summary",
    ):
        if not record.get(key):
            flags.append(f"missing_{key}")
    if record.get("win_condition") == "unknown":
        flags.append("missing_win_condition")
    return flags


def _game_summary(record: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "memory_version": MEMORY_VERSION,
        "game_id": record.get("game_id", ""),
        "saved_at": record.get("saved_at", ""),
        "title": record.get("title", ""),
        "board_config": record.get("board_config", ""),
        "player_count": record.get("player_count", 0),
        "players": record.get("players", []),
        "win_condition": record.get("win_condition", "unknown"),
        "has_sheriff": record.get("has_sheriff", False),
        "final_winner": record.get("final_winner", "unknown"),
        "one_line_summary": record.get("one_line_summary", ""),
        "content_hash": record.get("content_hash", ""),
        "quality_flags": record.get("quality_flags", []),
    }


def _load_index(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, Any]:
    paths = _ensure_memory_dirs(memory_dir)
    index = _read_json(paths["index"], {"memory_version": MEMORY_VERSION, "games": [], "players": []})
    if not isinstance(index, dict):
        raise ValueError("memory index must be an object")
    index.setdefault("memory_version", MEMORY_VERSION)
    index.setdefault("games", [])
    index.setdefault("players", [])
    return index


def _write_index(games: list[dict[str, Any]], profiles: dict[str, dict[str, Any]], memory_dir: str | Path) -> None:
    paths = _ensure_memory_dirs(memory_dir)
    index = {
        "memory_version": MEMORY_VERSION,
        "updated_at": _utc_now(),
        "games": [_game_summary(game) for game in games],
        "players": [
            {
                "player_name": profile.get("player_name", ""),
                "appearance_count": profile.get("appearance_count", 0),
                "game_ids": profile.get("game_ids", []),
                "sample_warning": profile.get("sample_warning", ""),
            }
            for profile in profiles.values()
        ],
    }
    _write_json(paths["index"], index)


def _load_all_game_records(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> list[dict[str, Any]]:
    paths = _ensure_memory_dirs(memory_dir)
    games: list[dict[str, Any]] = []
    for path in sorted(paths["games"].glob("*.json")):
        game = _read_json(path, {})
        if isinstance(game, dict):
            games.append(game)
    games.sort(key=lambda item: str(item.get("saved_at", "")))
    return games


def _write_profiles(profiles: dict[str, dict[str, Any]], memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> None:
    paths = _ensure_memory_dirs(memory_dir)
    if paths["profiles"].exists():
        for path in paths["profiles"].glob("*.json"):
            path.unlink()
    for player_name, profile in profiles.items():
        _write_json(paths["profiles"] / f"{_safe_name(player_name)}.json", profile)


def rebuild_player_profiles(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, dict[str, Any]]:
    """Rebuild player style profiles from saved games only."""

    games = _load_all_game_records(memory_dir)
    profiles = rebuild_profiles_from_games(games)
    _write_profiles(profiles, memory_dir)
    _write_index(games, profiles, memory_dir)
    return profiles


def save_current_game_memory(
    *,
    raw_input_text: str = "",
    config: Any | None = None,
    events: Sequence[Any] | None = None,
    result: Any | None = None,
    selected_player: str = "",
    title: str = "",
    game_id: str | None = None,
    board_config: str = "",
    memory_dir: str | Path = DEFAULT_MEMORY_DIR,
) -> dict[str, Any]:
    """Save the current replay to local memory after explicit user action."""

    paths = _ensure_memory_dirs(memory_dir)
    config_payload = _model_dump(config) if config is not None else _model_dump(getattr(result, "config", {}))
    if not isinstance(config_payload, dict):
        config_payload = {}
    event_payload = _event_dicts(events if events is not None else getattr(result, "events", []))
    classified = _classify_events(event_payload)
    players = list(config_payload.get("players") or [])
    win_condition = str(config_payload.get("win_condition") or "unknown")
    if win_condition not in {"kill_side", "kill_all"}:
        win_condition = "unknown"
    has_sheriff = bool(config_payload.get("has_sheriff", False))
    final_report = _report_payload(result)
    review_summary = _review_summary_payload(result)
    one_line_summary = _first_nonempty(
        _one_line_game_summary(event_payload),
        review_summary.get("headline") if isinstance(review_summary, dict) else "",
        title,
        "本地保存的 WolfLens 复盘",
    )
    base_record: dict[str, Any] = {
        "memory_version": MEMORY_VERSION,
        "game_id": "",
        "saved_at": _utc_now(),
        "title": one_line_summary,
        "board_config": board_config or str(config_payload.get("ruleset") or ""),
        "player_count": len(players),
        "players": [{"player_name": str(player)} for player in players],
        "win_condition": win_condition,
        "has_sheriff": has_sheriff,
        "final_winner": "unknown",
        "raw_input_text": raw_input_text,
        "phase_summary": _summarize_phases(event_payload),
        "events": event_payload,
        "votes": classified["votes"],
        "deaths": classified["deaths"],
        "sheriff_events": classified["sheriff_events"],
        "selected_player": selected_player,
        "final_report": final_report,
        "selected_player_advice": _advice_payload(result, selected_player),
        "good_faction_advice": _model_dump(getattr(result, "good_advice", {})) if result is not None else {},
        "wolf_faction_advice": _model_dump(getattr(result, "wolf_analysis", {})) if result is not None else {},
        "review_summary": review_summary,
        "quality_flags": [],
        "content_hash": "",
        "one_line_summary": one_line_summary,
        "memory_boundary_note": "历史画像只用于复盘风格参考，不直接参与本局身份判断。",
    }
    base_record["content_hash"] = _content_hash(base_record)
    clean_game_id = game_id or f"game-{base_record['content_hash'][:12]}"
    base_record["game_id"] = _required_text(clean_game_id, "game_id")
    base_record["quality_flags"] = _quality_flags(base_record)

    games = _load_all_game_records(memory_dir)
    for existing in games:
        if existing.get("game_id") == base_record["game_id"]:
            raise DuplicateMemoryError("这局已经保存过", str(existing.get("game_id")))
        if existing.get("content_hash") == base_record["content_hash"]:
            raise DuplicateMemoryError("这局已经保存过", str(existing.get("game_id")))

    _write_json(paths["games"] / f"{_safe_name(base_record['game_id'])}.json", base_record)
    profiles = rebuild_player_profiles(memory_dir)
    return {"status": "saved", "game": base_record, "profiles": profiles}


def delete_game_memory(game_id: str, memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, Any]:
    """Delete one saved game and rebuild all player profiles."""

    clean_game_id = _required_text(game_id, "game_id")
    paths = _ensure_memory_dirs(memory_dir)
    target = paths["games"] / f"{_safe_name(clean_game_id)}.json"
    deleted = False
    if target.exists():
        target.unlink()
        deleted = True
    else:
        for path in paths["games"].glob("*.json"):
            game = _read_json(path, {})
            if isinstance(game, dict) and game.get("game_id") == clean_game_id:
                path.unlink()
                deleted = True
                break
    if not deleted:
        raise ValueError(f"unknown game_id: {clean_game_id}")
    profiles = rebuild_player_profiles(memory_dir)
    return {"status": "deleted", "game_id": clean_game_id, "profiles": profiles}


def list_saved_games(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> list[dict[str, Any]]:
    """Return saved game summaries newest first."""

    games = _load_all_game_records(memory_dir)
    if games:
        profiles = {
            profile.get("player_name", ""): profile
            for profile in list_player_profiles(memory_dir)
        }
        _write_index(games, profiles, memory_dir)
    return [_game_summary(game) for game in sorted(games, key=lambda item: str(item.get("saved_at", "")), reverse=True)]


def load_game_memory(game_id: str, memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, Any] | None:
    clean_game_id = _required_text(game_id, "game_id")
    for game in _load_all_game_records(memory_dir):
        if game.get("game_id") == clean_game_id:
            return game
    return None


def list_player_profiles(memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> list[dict[str, Any]]:
    paths = _ensure_memory_dirs(memory_dir)
    profiles: list[dict[str, Any]] = []
    for path in sorted(paths["profiles"].glob("*.json")):
        profile = _read_json(path, {})
        if isinstance(profile, dict):
            profiles.append(profile)
    if not profiles and _load_all_game_records(memory_dir):
        profiles = list(rebuild_player_profiles(memory_dir).values())
    return sorted(profiles, key=lambda item: str(item.get("player_name", "")))


def load_player_profile(player_name: str, memory_dir: str | Path = DEFAULT_MEMORY_DIR) -> dict[str, Any] | None:
    clean_player_name = _required_text(player_name, "player_name")
    for profile in list_player_profiles(memory_dir):
        if profile.get("player_name") == clean_player_name:
            return profile
    return None


def _required_text(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value.strip()


def _text_list(values: Sequence[str] | None, field_name: str) -> list[str]:
    if values is None:
        return []
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{field_name} must be a list of strings")
    return list(dict.fromkeys(_required_text(value, field_name) for value in values))


def _visibility_scope(value: Any) -> VisibilityScope:
    if value not in {"visible_events", "all_events"}:
        raise ValueError("visibility_scope must be visible_events or all_events")
    return value


def _load_store(store_path: str | Path) -> dict[str, Any]:
    path = Path(store_path)
    if not path.exists():
        return _empty_store()
    try:
        store = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid memory store: {path}") from exc
    if not isinstance(store, dict):
        raise ValueError("memory store root must be an object")
    if store.get("version") != STORE_VERSION:
        raise ValueError(f"unsupported memory store version: {store.get('version')}")
    if not isinstance(store.get("games"), list) or not isinstance(store.get("players"), dict):
        raise ValueError("memory store must contain games list and players object")
    return store


def _write_store(store: dict[str, Any], store_path: str | Path) -> None:
    path = Path(store_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(f"{path.suffix}.tmp")
    temporary_path.write_text(
        json.dumps(store, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)


def _evidence_ref(
    *,
    game_id: str,
    evidence_ids: Sequence[str],
    visibility_scope: VisibilityScope,
    visible_through_phase: str | None,
) -> dict[str, Any]:
    visibility_scope = _visibility_scope(visibility_scope)
    if visibility_scope == "visible_events" and not visible_through_phase:
        raise ValueError("visible_through_phase is required for visible_events observations")
    return {
        "game_id": game_id,
        "evidence_ids": _text_list(evidence_ids, "evidence_ids"),
        "visibility_scope": visibility_scope,
        "visible_through_phase": visible_through_phase,
    }


def _normalize_patterns(
    observed_patterns: Sequence[Mapping[str, Any]] | None,
    *,
    game_id: str,
    fallback_evidence_ids: Sequence[str],
    visibility_scope: VisibilityScope,
    visible_through_phase: str | None,
) -> list[dict[str, Any]]:
    patterns: list[dict[str, Any]] = []
    for item in observed_patterns or []:
        if not isinstance(item, Mapping):
            raise ValueError("each observed pattern must be an object")
        evidence_ids = _text_list(
            item.get("evidence_ids", fallback_evidence_ids),
            "observed_patterns.evidence_ids",
        )
        if not evidence_ids:
            raise ValueError("each observed pattern must include evidence_ids")
        pattern = _required_text(item.get("pattern"), "observed_patterns.pattern")
        patterns.append(
            {
                "pattern": pattern,
                "game_ids": [game_id],
                "evidence_ids": evidence_ids,
                "evidence_refs": [
                    _evidence_ref(
                        game_id=game_id,
                        evidence_ids=evidence_ids,
                        visibility_scope=visibility_scope,
                        visible_through_phase=visible_through_phase,
                    )
                ],
            }
        )
    return patterns


def _normalize_game_player(player: str | Mapping[str, Any], game_id: str) -> dict[str, Any]:
    if isinstance(player, str):
        return {
            "player_name": _required_text(player, "players.player_name"),
            "style_summary": "",
            "observed_patterns": [],
            "evidence_ids": [],
        }
    if not isinstance(player, Mapping):
        raise ValueError("each player must be a name or an object")
    player_name = _required_text(player.get("player_name"), "players.player_name")
    style_summary = str(player.get("style_summary", "")).strip()
    evidence_ids = _text_list(player.get("evidence_ids"), "players.evidence_ids")
    visibility_scope = _visibility_scope(player.get("visibility_scope", "visible_events"))
    visible_through_phase = player.get("visible_through_phase")
    patterns = _normalize_patterns(
        player.get("observed_patterns"),
        game_id=game_id,
        fallback_evidence_ids=evidence_ids,
        visibility_scope=visibility_scope,
        visible_through_phase=visible_through_phase,
    )
    if style_summary and not evidence_ids:
        raise ValueError("a per-game style_summary must include evidence_ids")
    if (style_summary or patterns) and visibility_scope == "visible_events" and not visible_through_phase:
        raise ValueError("visible_through_phase is required for visible_events observations")
    return {
        "player_name": player_name,
        "style_summary": style_summary,
        "observed_patterns": patterns,
        "evidence_ids": evidence_ids,
        "visibility_scope": visibility_scope,
        "visible_through_phase": visible_through_phase,
    }


def _normalize_key_claims(key_claims: Sequence[Mapping[str, Any]] | None, game_id: str) -> list[dict[str, Any]]:
    claims: list[dict[str, Any]] = []
    for item in key_claims or []:
        if not isinstance(item, Mapping):
            raise ValueError("each key claim must be an object")
        evidence_ids = _text_list(item.get("evidence_ids"), "key_claims.evidence_ids")
        if not evidence_ids:
            raise ValueError("each key claim must include evidence_ids")
        visibility_scope = _visibility_scope(item.get("visibility_scope", "visible_events"))
        visible_through_phase = item.get("visible_through_phase")
        if visibility_scope == "visible_events" and not visible_through_phase:
            raise ValueError("visible_through_phase is required for visible_events key claims")
        claims.append(
            {
                "claim": _required_text(item.get("claim"), "key_claims.claim"),
                "player_name": str(item.get("player_name", "")).strip(),
                "game_id": game_id,
                "evidence_ids": evidence_ids,
                "visibility_scope": visibility_scope,
                "visible_through_phase": visible_through_phase,
            }
        )
    return claims


def save_game_record(
    *,
    game_id: str,
    players: Sequence[str | Mapping[str, Any]],
    raw_text_summary: str = "",
    phases: Sequence[Mapping[str, Any]] | None = None,
    key_claims: Sequence[Mapping[str, Any]] | None = None,
    created_at: str | None = None,
    store_path: str | Path = DEFAULT_MEMORY_STORE_PATH,
) -> dict[str, Any]:
    """Save an explicitly requested local replay summary without raw input text.

    This function is intentionally not called by the analysis pipeline. Callers
    decide when the user has opted in to local persistence.
    """

    clean_game_id = _required_text(game_id, "game_id")
    clean_players = [_normalize_game_player(player, clean_game_id) for player in players]
    player_names = [player["player_name"] for player in clean_players]
    if len(player_names) != len(set(player_names)):
        raise ValueError("players must contain unique player_name values")
    record = {
        "game_id": clean_game_id,
        "created_at": created_at or _utc_now(),
        "raw_text_summary": str(raw_text_summary).strip(),
        "players": clean_players,
        "phases": [dict(phase) for phase in phases or []],
        "key_claims": _normalize_key_claims(key_claims, clean_game_id),
    }
    store = _load_store(store_path)
    existing_index = next(
        (index for index, game in enumerate(store["games"]) if game.get("game_id") == clean_game_id),
        None,
    )
    if existing_index is None:
        store["games"].append(record)
    else:
        store["games"][existing_index] = record
    _write_store(store, store_path)
    return record


def load_game_records(store_path: str | Path = DEFAULT_MEMORY_STORE_PATH) -> list[dict[str, Any]]:
    """Return locally saved replay summaries in insertion order."""

    return _load_store(store_path)["games"]


def update_player_memory(
    player_name: str,
    *,
    game_id: str,
    style_summary: str = "",
    observed_patterns: Sequence[Mapping[str, Any]] | None = None,
    evidence_ids: Sequence[str] | None = None,
    visibility_scope: VisibilityScope = "visible_events",
    visible_through_phase: str | None = None,
    store_path: str | Path = DEFAULT_MEMORY_STORE_PATH,
) -> dict[str, Any]:
    """Aggregate one player's observable in-game style using exact-name matching."""

    clean_player_name = _required_text(player_name, "player_name")
    clean_game_id = _required_text(game_id, "game_id")
    clean_summary = style_summary.strip()
    clean_evidence_ids = _text_list(evidence_ids, "evidence_ids")
    visibility_scope = _visibility_scope(visibility_scope)
    patterns = _normalize_patterns(
        observed_patterns,
        game_id=clean_game_id,
        fallback_evidence_ids=clean_evidence_ids,
        visibility_scope=visibility_scope,
        visible_through_phase=visible_through_phase,
    )
    if clean_summary and not clean_evidence_ids:
        raise ValueError("style_summary must include evidence_ids")
    if (clean_summary or patterns) and visibility_scope == "visible_events" and not visible_through_phase:
        raise ValueError("visible_through_phase is required for visible_events observations")

    store = _load_store(store_path)
    matching_game = next((game for game in store["games"] if game.get("game_id") == clean_game_id), None)
    if matching_game is None:
        raise ValueError(f"unknown game_id: {clean_game_id}")
    saved_player_names = {player.get("player_name") for player in matching_game.get("players", [])}
    if clean_player_name not in saved_player_names:
        raise ValueError(f"player_name is not recorded in game {clean_game_id}: {clean_player_name}")

    memory = store["players"].setdefault(
        clean_player_name,
        {
            "player_name": clean_player_name,
            "appearances": 0,
            "game_ids": [],
            "style_summary": "",
            "style_history": [],
            "observed_patterns": [],
            "evidence_refs": [],
            "last_updated": "",
        },
    )
    if clean_game_id not in memory["game_ids"]:
        memory["game_ids"].append(clean_game_id)
    memory["appearances"] = len(memory["game_ids"])

    if clean_summary:
        summary_ref = _evidence_ref(
            game_id=clean_game_id,
            evidence_ids=clean_evidence_ids,
            visibility_scope=visibility_scope,
            visible_through_phase=visible_through_phase,
        )
        history_item = {"summary": clean_summary, **summary_ref}
        if history_item not in memory["style_history"]:
            memory["style_history"].append(history_item)
        memory["style_summary"] = clean_summary
        if summary_ref not in memory["evidence_refs"]:
            memory["evidence_refs"].append(summary_ref)

    for pattern in patterns:
        existing_pattern = next(
            (item for item in memory["observed_patterns"] if item["pattern"] == pattern["pattern"]),
            None,
        )
        if existing_pattern is None:
            memory["observed_patterns"].append(pattern)
            existing_pattern = pattern
        else:
            existing_pattern["game_ids"] = list(dict.fromkeys(existing_pattern["game_ids"] + pattern["game_ids"]))
            existing_pattern["evidence_ids"] = list(
                dict.fromkeys(existing_pattern["evidence_ids"] + pattern["evidence_ids"])
            )
            for evidence_ref in pattern["evidence_refs"]:
                if evidence_ref not in existing_pattern["evidence_refs"]:
                    existing_pattern["evidence_refs"].append(evidence_ref)
        for evidence_ref in existing_pattern["evidence_refs"]:
            if evidence_ref not in memory["evidence_refs"]:
                memory["evidence_refs"].append(evidence_ref)

    memory["last_updated"] = _utc_now()
    _write_store(store, store_path)
    return memory


def get_player_memory(
    player_name: str,
    store_path: str | Path = DEFAULT_MEMORY_STORE_PATH,
) -> dict[str, Any] | None:
    """Return one exact-name player memory, or None when it has not been saved."""

    return _load_store(store_path)["players"].get(player_name)


def list_player_memories(store_path: str | Path = DEFAULT_MEMORY_STORE_PATH) -> list[dict[str, Any]]:
    """Return all exact-name player memories sorted by player name."""

    memories = _load_store(store_path)["players"].values()
    return sorted(memories, key=lambda item: item["player_name"])
