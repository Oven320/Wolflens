from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal


STORE_VERSION = 1
DEFAULT_MEMORY_STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "memory_store.json"
VisibilityScope = Literal["visible_events", "all_events"]


def _empty_store() -> dict[str, Any]:
    return {"version": STORE_VERSION, "games": [], "players": {}}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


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
