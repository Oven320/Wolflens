from __future__ import annotations

import json
import re
from typing import Any


REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
REQUIRED_FIELDS = ("title", "phenomenon", "analysis", "advice", "evidence_refs")
BAD_PHRASES = [
    "这局不是单纯旁观位",
    "D1首置位表达位",
    "做得好的地方是",
    "风险是",
    "稳妥选择是",
    "他至少说过",
    "公开记录是",
    "和 P1 直接相关",
    "少一点噪音，判断会更稳",
    "你先说站边的第一理由",
    "票落到 X 后，如果理由没接上",
    "狼队可以顺势把他包装成抗推位",
    "这张牌更像预言家、被点名、表水",
    "复盘时可以回到这条发言或动作核对",
]


class SchemaRepairBlocked(ValueError):
    pass


def repair_review_output(output: Any, selected_player: str, profile: dict[str, Any] | None = None) -> dict[str, Any]:
    flags: list[str] = []
    value = _parse_output(output)
    if value is None:
        raise SchemaRepairBlocked("invalid_json_output")
    value = _remove_cause(value, flags)
    value.setdefault("schema_version", "wolflens_agent_v1")
    value.setdefault("quality_flags", [])
    for block_name in REQUIRED_BLOCKS:
        block = value.get(block_name)
        if not isinstance(block, dict):
            block = {}
            value[block_name] = block
            flags.append(f"filled_missing_{block_name}")
        for field in REQUIRED_FIELDS:
            if field not in block:
                block[field] = [] if field == "evidence_refs" else ""
                flags.append(f"filled_missing_{block_name}_{field}")
        if not isinstance(block.get("evidence_refs"), list):
            block["evidence_refs"] = [str(block["evidence_refs"])]
            flags.append(f"normalized_{block_name}_evidence_refs")
    personal = value["selected_player_advice"]
    player_in_output = str(personal.get("player_id") or selected_player)
    if player_in_output != selected_player:
        raise SchemaRepairBlocked(f"selected_player_mismatch:{player_in_output}!={selected_player}")
    personal["player_id"] = selected_player

    visible_value = _visible_review_payload(value)
    all_text = json.dumps(visible_value, ensure_ascii=False)
    bad = [phrase for phrase in BAD_PHRASES if phrase in all_text]
    if bad:
        raise SchemaRepairBlocked("bad_template_phrase:" + ",".join(bad[:3]))
    death_status = (profile or {}).get("death_or_exit", {}).get("status")
    if death_status and death_status != "alive" and re.search(rf"下一轮\s*{re.escape(selected_player)}|{re.escape(selected_player)}\s*下一轮", all_text):
        raise SchemaRepairBlocked("dead_player_next_round_advice")
    if selected_player == "P7" and death_status == "night_kill" and not (profile or {}).get("legacy_info"):
        raise SchemaRepairBlocked("p7_night_dead_missing_legacy_info")
    value["quality_flags"] = sorted(set(list(value.get("quality_flags") or []) + flags))
    return value


def _parse_output(output: Any) -> dict[str, Any] | None:
    if isinstance(output, dict):
        return output
    text = str(output or "").strip()
    if not text:
        return None
    if text.startswith("```"):
        text = text.strip("`")
        text = text.removeprefix("json").strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            return None
        try:
            parsed = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
    return parsed if isinstance(parsed, dict) else None


def _remove_cause(value: Any, flags: list[str]) -> Any:
    if isinstance(value, dict):
        if "cause" in value:
            value.pop("cause", None)
            flags.append("removed_cause")
        for key, item in list(value.items()):
            value[key] = _remove_cause(item, flags)
    elif isinstance(value, list):
        return [_remove_cause(item, flags) for item in value]
    return value


def _visible_review_payload(value: dict[str, Any]) -> dict[str, Any]:
    """Return only user-facing review text for policy/template checks."""

    visible: dict[str, Any] = {"quality_flags": value.get("quality_flags", [])}
    for block_name in REQUIRED_BLOCKS:
        block = value.get(block_name)
        if isinstance(block, dict):
            visible[block_name] = {
                key: block.get(key)
                for key in ("player_id", "title", "phenomenon", "analysis", "advice")
                if key in block
            }
    return visible
