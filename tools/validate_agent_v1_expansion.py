from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
IN_PATH = ROOT / "data" / "agent_v1_expansion_v1" / "analysis_records.agent_v1_expanded.approved.jsonl"
REPORT_PATH = ROOT / "data" / "agent_v1_expansion_v1" / "validation_report.json"
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
BAD_PHRASES = (
    "这局不是单纯旁观位",
    "可见信息里最该回看的点是",
    "做得好的地方是",
    "风险是",
    "稳妥选择是",
    "不要被带节奏",
    "看票型",
    "进行分析",
    "该模块",
)
KEY_PLAYERS = {"P2", "P4", "P5", "P6", "P7", "P8", "P9", "P10"}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if line.strip():
            row = json.loads(line)
            row["_line_no"] = line_no
            rows.append(row)
    return rows


def iter_text(value: Any):
    if isinstance(value, dict):
        for item in value.values():
            yield from iter_text(item)
    elif isinstance(value, list):
        for item in value:
            yield from iter_text(item)
    elif isinstance(value, str):
        yield value


def has_key(value: Any, key: str) -> bool:
    if isinstance(value, dict):
        return key in value or any(has_key(item, key) for item in value.values())
    if isinstance(value, list):
        return any(has_key(item, key) for item in value)
    return False


def visible_text(row: dict[str, Any]) -> str:
    visible: dict[str, Any] = {}
    for block_name in REQUIRED_BLOCKS:
        block = row.get(block_name)
        if isinstance(block, dict):
            visible[block_name] = {
                key: block.get(key)
                for key in ("player_id", "title", "phenomenon", "analysis", "advice")
                if key in block
            }
    return "\n".join(iter_text(visible))


def evidence_dump(row: dict[str, Any]) -> bool:
    personal = row.get("selected_player_advice") or {}
    phenomenon = str(personal.get("phenomenon") or "")
    if "可见信息里最该回看的点是" in phenomenon:
        return True
    if phenomenon.count("；") >= 2 and len(phenomenon) > 180:
        return True
    return False


def dead_forward_advice(row: dict[str, Any]) -> bool:
    player = row.get("selected_player")
    text = "\n".join(iter_text(row.get("selected_player_advice") or {}))
    if not any(token in text for token in ("离场", "出局", "倒牌", "夜死", "第一夜")):
        return False
    stripped = text.replace("不是看他下一轮", "").replace("不是讨论他下一轮", "")
    return f"{player} 下一轮" in stripped or f"下一轮 {player}" in stripped


def validate_row(row: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    line = row.get("_line_no")
    player = row.get("selected_player")
    if row.get("record_type") != "AnalysisRecord":
        issues.append(f"line {line}: record_type must be AnalysisRecord")
    if row.get("source_level") != "human_supervised_seed" or not row.get("not_gold"):
        issues.append(f"line {line}: source/not_gold marker missing")
    if not row.get("usable_for_sft"):
        issues.append(f"line {line}: usable_for_sft must be true")
    for block_name in REQUIRED_BLOCKS:
        block = row.get(block_name)
        if not isinstance(block, dict):
            issues.append(f"line {line}: missing {block_name}")
            continue
        for field in ("title", "phenomenon", "analysis", "advice", "evidence_refs"):
            if field not in block or block[field] in ("", [], None):
                issues.append(f"line {line}: {block_name}.{field} empty")
    if has_key(row, "cause"):
        issues.append(f"line {line}: forbidden cause field")
    text = visible_text(row)
    if player and player not in text:
        issues.append(f"line {line}: selected player missing in visible text")
    refs = row.get("selected_player_advice", {}).get("evidence_refs") or []
    if player and not any(player in str(ref) for ref in refs):
        issues.append(f"line {line}: selected player evidence missing")
    for phrase in BAD_PHRASES:
        if phrase in text:
            issues.append(f"line {line}: bad phrase {phrase}")
    if evidence_dump(row):
        issues.append(f"line {line}: evidence dump phenomenon")
    if dead_forward_advice(row):
        issues.append(f"line {line}: dead player forward advice")
    if row.get("game_id") == "rs_seed_9p_standard" and player == "P7":
        if "P8" not in text or "P3" not in text or "第一夜" not in text:
            issues.append(f"line {line}: P7 lacks legacy anchors")
        if "压力票" in text:
            issues.append(f"line {line}: P7 pressure vote error")
    return issues


def main() -> None:
    rows = load_jsonl(IN_PATH)
    issues: list[str] = []
    for row in rows:
        issues.extend(validate_row(row))
    by_game = Counter(row.get("game_id") for row in rows)
    selected_pairs = {(row.get("game_id"), row.get("selected_player")) for row in rows}
    players = {row.get("selected_player") for row in rows}
    if len(rows) < 60:
        issues.append(f"approved rows must be >=60, got {len(rows)}")
    if not {"rs_seed_6p_standard", "rs_seed_9p_standard", "rs_seed_12p_standard"}.issubset(by_game):
        issues.append("missing 6p/9p/12p coverage")
    if not KEY_PLAYERS.issubset(players):
        issues.append(f"missing key players: {sorted(KEY_PLAYERS - players)}")
    for game_id, count in by_game.items():
        if count < 6:
            issues.append(f"{game_id} has too few rows: {count}")
    assistant_hashes = Counter()
    for row in rows:
        payload = {block: row.get(block) for block in REQUIRED_BLOCKS}
        assistant_hashes[json.dumps(payload, ensure_ascii=False, sort_keys=True)] += 1
    duplicate_payloads = sum(1 for count in assistant_hashes.values() if count > 1)
    if duplicate_payloads:
        issues.append(f"duplicate full assistant payloads: {duplicate_payloads}")
    report = {
        "status": "ok" if not issues else "failed",
        "rows": len(rows),
        "by_game": by_game,
        "selected_pairs": len(selected_pairs),
        "task_types": Counter(row.get("task_type") for row in rows),
        "issues": issues,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
