from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

FeedbackTargetType = Literal[
    "claim",
    "evidence",
    "advice",
    "player_profile",
    "risk",
    "personal_advice",
    "team_advice",
    "summary_advice",
]
FeedbackAction = Literal["accept", "reject", "edit", "downscope", "needs_evidence"]
FeedbackScope = Literal["this_game_only", "future_same_player", "future_all_reports", "current_game", "future_similar_cases"]

DEFAULT_FEEDBACK_STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "feedback_store.json"
STORE_VERSION = "wolflens_feedback_v1"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _read_store(path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> dict[str, Any]:
    store_path = Path(path)
    if not store_path.exists():
        return {"version": STORE_VERSION, "feedback": [], "preferences": []}
    try:
        data = json.loads(store_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid feedback store json: {store_path}") from exc
    if not isinstance(data, dict):
        raise ValueError("feedback store must be a json object")
    data.setdefault("version", STORE_VERSION)
    data.setdefault("feedback", [])
    data.setdefault("preferences", [])
    if not isinstance(data["feedback"], list):
        data["feedback"] = []
    if not isinstance(data["preferences"], list):
        data["preferences"] = []
    return data


def _write_store(data: dict[str, Any], path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> None:
    store_path = Path(path)
    store_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = store_path.with_suffix(f"{store_path.suffix}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(store_path)


def stable_game_id(config: Any = None, events: list[Any] | None = None, raw_text: str = "") -> str:
    """Build a stable local feedback id without storing the full original log."""

    players = getattr(config, "players", None) or (config or {}).get("players", []) if config is not None else []
    event_payload = []
    for event in events or []:
        if hasattr(event, "model_dump"):
            item = event.model_dump()
        elif isinstance(event, dict):
            item = event
        else:
            item = {"repr": repr(event)}
        event_payload.append(
            {
                "event_id": item.get("event_id"),
                "round_id": item.get("round_id"),
                "phase": item.get("phase"),
                "actor": item.get("actor"),
                "target": item.get("target"),
                "content": item.get("content"),
                "public": item.get("public", True),
            }
        )
    payload = {
        "players": list(players or []),
        "event_count": len(event_payload),
        "events": event_payload,
        "raw_hash": hashlib.sha256(raw_text.encode("utf-8")).hexdigest() if raw_text else "",
    }
    digest = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    return f"game-{digest[:16]}"


def make_feedback_record(
    *,
    game_id: str,
    target_type: FeedbackTargetType,
    target_id: str,
    original_text: str = "",
    user_action: FeedbackAction,
    user_revision: str = "",
    reason: str = "",
    related_event_ids: list[str] | None = None,
    related_evidence_ids: list[str] | None = None,
    player_id: str = "",
    focus_type: str = "",
    apply_scope: FeedbackScope = "this_game_only",
    opt_in_memory: bool = False,
) -> dict[str, Any]:
    """Create a traceable feedback record.

    The caller should pass concise output text, not full raw game logs.
    """

    seed = "|".join([game_id, target_type, target_id, user_action, user_revision, reason, _utc_now()])
    return {
        "feedback_id": "fb-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16],
        "created_at": _utc_now(),
        "game_id": game_id,
        "target_type": target_type,
        "target_id": target_id,
        "player_id": _clip(player_id, 80),
        "original_text": _clip(original_text),
        "user_action": user_action,
        "user_revision": _clip(user_revision),
        "reason": _clip(reason),
        "related_event_ids": list(dict.fromkeys(related_event_ids or [])),
        "related_evidence_ids": list(dict.fromkeys(related_evidence_ids or [])),
        "focus_type": _clip(focus_type, 80),
        "apply_scope": apply_scope,
        "opt_in_memory": bool(opt_in_memory),
        "warnings": feedback_warnings(user_revision, related_evidence_ids or []),
    }


def save_feedback(record: dict[str, Any], path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> dict[str, Any]:
    data = _read_store(path)
    data["feedback"].append(record)
    _write_store(data, path)
    return record


def distill_preference_rule(record: dict[str, Any]) -> dict[str, Any] | None:
    """Distill an opt-in edit into a weak reusable style preference.

    This is inference-time preference memory, not model training.
    """

    if not record.get("opt_in_memory") or record.get("user_action") != "edit":
        return None
    revision = str(record.get("user_revision") or "").strip()
    if not revision:
        return None
    reason = str(record.get("reason") or "").strip()
    focus_type = str(record.get("focus_type") or "generic_review").strip() or "generic_review"
    target_type = str(record.get("target_type") or "advice")
    avoid_patterns = ["不要写成现象/分析/建议", "不要每条都说收益风险"]
    prefer_patterns = ["先指出最值得追问的一条线", "用自然复盘口吻给下一轮说法"]
    if "太强硬" in reason or "不准" in reason:
        avoid_patterns.append("不要把复查优先级写成定罪")
        prefer_patterns.append("把强结论降级为偏像、值得复查或需要补逻辑")
    if "证据不足" in reason:
        avoid_patterns.append("不要在证据不足时给强身份判断")
        prefer_patterns.append("先补证据来源或追问问题")
    if "模板" in reason or "不像" in reason:
        avoid_patterns.append("不要套固定开头或换名模板")
        prefer_patterns.append("按该玩家自己的发言、落票或受压点来写")
    seed = "|".join([str(record.get("feedback_id")), focus_type, revision[:120]])
    now = _utc_now()
    preference_id = "pref-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]
    removed = ["现象/分析/建议", "收益是/风险在于"]
    if "模板" in reason:
        removed.append("这轮要重点听")
    added = list(dict.fromkeys(prefer_patterns))
    evidence_guard = ["不能新增 evidence_id", "不能改变 risk_level", "不能改变身份判断", "不能把偏好写入玩家画像事实"]
    return {
        "card_id": preference_id,
        "preference_id": preference_id,
        "source_feedback_ids": [str(record.get("feedback_id"))],
        "game_id": str(record.get("game_id") or ""),
        "scope": _preference_scope(target_type),
        "target_type": target_type,
        "player_id": str(record.get("player_id") or ""),
        "focus_type": focus_type,
        "context_signature": {
            "alive_status": "",
            "phase_scope": "",
            "event_types": [],
            "relation_tags": _relation_tags_from_text(revision + " " + reason),
            "uncertainty": "medium",
        },
        "edit_delta": {
            "original_summary": _summarize_edit_text(str(record.get("original_text") or "")),
            "revision_summary": _summarize_edit_text(revision),
            "removed_patterns": list(dict.fromkeys(removed)),
            "added_patterns": added,
            "tone_change": _tone_change(reason),
            "assertion_change": "弱化强断言" if "强硬" in reason or "不准" in reason else "保持证据约束",
        },
        "preference_rule": {
            "prefer": added,
            "avoid": list(dict.fromkeys(avoid_patterns)),
            "evidence_guard": evidence_guard,
        },
        "avoid_patterns": list(dict.fromkeys(avoid_patterns)),
        "prefer_patterns": list(dict.fromkeys(prefer_patterns)),
        "example_revision": _clip(revision, 220),
        "reason": _clip(reason, 200),
        "strength": 1,
        "evidence_constraints": evidence_guard,
        "retrieval_keys": list(
            dict.fromkeys(
                [
                    focus_type,
                    *_relation_tags_from_text(revision + " " + reason),
                    *_keywords_from_reason(reason),
                ]
            )
        )[:8],
        "use_count": 0,
        "success_count": 0,
        "failure_count": 0,
        "disabled": False,
        "last_used": "",
        "created_at": now,
    }


def save_preference_rule(rule: dict[str, Any], path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> dict[str, Any]:
    data = _read_store(path)
    existing = data.get("preferences", [])
    merged = False
    for item in existing:
        if (
            item.get("scope") == rule.get("scope")
            and item.get("focus_type") == rule.get("focus_type")
            and item.get("avoid_patterns") == rule.get("avoid_patterns")
            and item.get("prefer_patterns") == rule.get("prefer_patterns")
        ):
            item["strength"] = min(5, int(item.get("strength", 1) or 1) + 1)
            item.setdefault("source_feedback_ids", [])
            item["source_feedback_ids"] = list(dict.fromkeys(item["source_feedback_ids"] + rule.get("source_feedback_ids", [])))
            item["last_used"] = _utc_now()
            merged = True
            rule = item
            break
    if not merged:
        existing.append(rule)
    data["preferences"] = existing
    _write_store(data, path)
    return rule


def save_feedback_with_optional_preference(record: dict[str, Any], path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> tuple[dict[str, Any], dict[str, Any] | None]:
    saved = save_feedback(record, path)
    rule = distill_preference_rule(saved)
    if rule:
        rule = save_preference_rule(rule, path)
    return saved, rule


def list_feedback(
    *,
    game_id: str | None = None,
    opt_in_only: bool = False,
    path: str | Path = DEFAULT_FEEDBACK_STORE_PATH,
) -> list[dict[str, Any]]:
    records = [item for item in _read_store(path).get("feedback", []) if isinstance(item, dict)]
    if game_id:
        records = [item for item in records if item.get("game_id") == game_id]
    if opt_in_only:
        records = [item for item in records if item.get("opt_in_memory") is True]
    return records


def list_preference_rules(path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> list[dict[str, Any]]:
    return [item for item in _read_store(path).get("preferences", []) if isinstance(item, dict)]


def retrieve_preference_rules(
    *,
    target_type: str | None = None,
    focus_type: str | None = None,
    reason: str = "",
    limit: int = 3,
    path: str | Path = DEFAULT_FEEDBACK_STORE_PATH,
) -> list[dict[str, Any]]:
    rules = list_preference_rules(path)
    scored: list[tuple[int, dict[str, Any]]] = []
    reason = reason or ""
    for rule in rules:
        if rule.get("disabled"):
            continue
        score = int(rule.get("strength", 1) or 1)
        if target_type and rule.get("target_type") == target_type:
            score += 3
        if focus_type and rule.get("focus_type") == focus_type:
            score += 4
        if reason and rule.get("reason") and str(rule.get("reason")) in reason:
            score += 1
        if focus_type and rule.get("focus_type") not in {focus_type, "", None}:
            score -= 2
        key_overlap = 0
        if reason:
            keys = [str(item) for item in rule.get("retrieval_keys", [])]
            key_overlap = sum(1 for key in keys if key and key in reason)
        score += key_overlap
        scored.append((score, rule))
    scored.sort(key=lambda pair: (pair[0], str(pair[1].get("last_used") or pair[1].get("created_at") or "")), reverse=True)
    selected = [rule for score, rule in scored if score > 0][: max(0, min(limit, 3))]
    return selected


def delete_preference_rule(preference_id: str, path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> bool:
    data = _read_store(path)
    before = len(data.get("preferences", []))
    data["preferences"] = [item for item in data.get("preferences", []) if item.get("preference_id") != preference_id]
    changed = len(data["preferences"]) != before
    if changed:
        _write_store(data, path)
    return changed


def set_preference_disabled(preference_id: str, disabled: bool = True, path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> bool:
    data = _read_store(path)
    changed = False
    for item in data.get("preferences", []):
        if item.get("preference_id") == preference_id or item.get("card_id") == preference_id:
            item["disabled"] = bool(disabled)
            changed = True
            break
    if changed:
        _write_store(data, path)
    return changed


def update_preference_effect(preference_id: str, *, success: bool, path: str | Path = DEFAULT_FEEDBACK_STORE_PATH) -> dict[str, Any] | None:
    data = _read_store(path)
    updated = None
    for item in data.get("preferences", []):
        if item.get("preference_id") == preference_id or item.get("card_id") == preference_id:
            item["use_count"] = int(item.get("use_count", 0) or 0) + 1
            if success:
                item["success_count"] = int(item.get("success_count", 0) or 0) + 1
                item["strength"] = min(5, int(item.get("strength", 1) or 1) + 1)
            else:
                item["failure_count"] = int(item.get("failure_count", 0) or 0) + 1
                item["strength"] = max(1, int(item.get("strength", 1) or 1) - 1)
            item["last_used"] = _utc_now()
            updated = item
            break
    if updated:
        _write_store(data, path)
    return updated


def latest_revisions_for_game(
    game_id: str,
    path: str | Path = DEFAULT_FEEDBACK_STORE_PATH,
) -> dict[str, str]:
    """Return latest edited outputs keyed by target_id for one game."""

    revisions: dict[str, str] = {}
    for item in list_feedback(game_id=game_id, path=path):
        if item.get("user_action") != "edit":
            continue
        target_id = str(item.get("target_id") or "")
        revision = str(item.get("user_revision") or "").strip()
        if target_id and revision:
            revisions[target_id] = revision
    return revisions


def summarize_feedback_preferences(
    path: str | Path = DEFAULT_FEEDBACK_STORE_PATH,
) -> list[str]:
    """Summarize opt-in feedback as weak style preferences, not model training."""

    preferences: list[str] = []
    for rule in retrieve_preference_rules(limit=3, path=path):
        avoid = "；".join(rule.get("avoid_patterns", [])[:2])
        prefer = "；".join(rule.get("prefer_patterns", [])[:2])
        focus = rule.get("focus_type") or "generic_review"
        preferences.append(f"偏好规则[{focus}]：避免 {avoid}；更偏好 {prefer}。")
    for item in list_feedback(opt_in_only=True, path=path):
        action = item.get("user_action")
        reason = str(item.get("reason") or "").strip()
        revision = str(item.get("user_revision") or "").strip()
        if action == "needs_evidence":
            preferences.append("输出建议时优先补充证据来源，避免直接下结论。")
        elif action == "downscope":
            preferences.append("把强结论降级为倾向性表达，避免定罪口吻。")
        elif revision:
            preferences.append(f"用户偏好类似表达：{revision[:80]}")
        elif reason:
            preferences.append(f"用户反馈偏好：{reason[:80]}")
    return list(dict.fromkeys(preferences))[:20]


def feedback_warnings(user_revision: str, related_evidence_ids: list[str] | None = None) -> list[str]:
    text = str(user_revision or "")
    warnings: list[str] = []
    strong = ["铁狼", "必狼", "一定是狼", "定狼", "百分百", "必出", "坐实"]
    if any(token in text for token in strong) and not related_evidence_ids:
        warnings.append("该修改可能缺少证据支撑，只作为表达偏好保存。")
    return warnings


def _preference_scope(target_type: str) -> str:
    if target_type in {"personal_advice", "advice"}:
        return "personal_advice"
    if target_type in {"team_advice"}:
        return "team_advice"
    if target_type in {"summary_advice", "claim"}:
        return "summary_advice"
    return str(target_type or "advice")


def _relation_tags_from_text(text: str) -> list[str]:
    tags = []
    for token in ["反打", "落票", "被质疑", "投票理由", "表水", "倒牌", "夜死", "放逐", "模板化", "证据不足"]:
        if token in text:
            tags.append(token)
    return tags


def _keywords_from_reason(reason: str) -> list[str]:
    mapping = {
        "太模板化": "建议太模板化",
        "太强硬": "弱化强断言",
        "证据不足": "证据不足",
        "不像": "用户复盘风格",
    }
    return [value for key, value in mapping.items() if key in reason]


def _summarize_edit_text(text: str) -> str:
    text = _clip(text, 120)
    if not text:
        return ""
    if "现象" in text or "分析" in text or "建议" in text:
        return "原建议偏结构化或模板化"
    return text


def _tone_change(reason: str) -> str:
    if "强硬" in reason:
        return "更克制、更少定罪口吻"
    if "模板" in reason or "不像" in reason:
        return "更自然、更具体"
    if "证据不足" in reason:
        return "更强调证据边界"
    return "更贴近用户复盘表达"


def _clip(text: str, limit: int = 800) -> str:
    text = str(text or "").strip()
    return text[:limit]
