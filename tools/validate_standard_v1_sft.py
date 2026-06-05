"""Validate WolfLens standard_v1 SFT smoke data."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
REQUIRED_BLOCK_FIELDS = ("phenomenon", "analysis", "advice", "evidence_refs")
TEMPLATE_BANS = [
    "这局不是单纯旁观位",
    "做得好的地方是",
    "风险是",
    "稳妥选择是",
    "投票理由没接上会被当成顺票",
    "复盘时可以回到这条发言或动作核对",
    "进行分析",
    "该模块",
]
HIDDEN_LEAK_REGEXES = [
    re.compile(r"(真实|实际|隐藏|夜间行动)[^。；\n]{0,12}(狼人|狼队|狼)\s*(刀|击杀)\s*P\d+"),
    re.compile(r"守卫\s*(守|守护|空守|自守)\s*P\d+"),
    re.compile(r"女巫\s*(救|解药救)\s*P\d+"),
    re.compile(r"(真实身份|身份真相|夜间行动真相)"),
]


def has_key(value: Any, key: str) -> bool:
    if isinstance(value, dict):
        return key in value or any(has_key(item, key) for item in value.values())
    if isinstance(value, list):
        return any(has_key(item, key) for item in value)
    return False


def iter_text(value: Any):
    if isinstance(value, dict):
        for item in value.values():
            yield from iter_text(item)
    elif isinstance(value, list):
        for item in value:
            yield from iter_text(item)
    elif isinstance(value, str):
        yield value


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8-sig") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            row["_line_no"] = line_no
            rows.append(row)
    return rows


def validate_row(row: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    line = row.get("_line_no")
    messages = row.get("messages")
    if not isinstance(messages, list) or [m.get("role") for m in messages] != ["system", "user", "assistant"]:
        return [f"line {line}: messages must be system/user/assistant"]
    try:
        assistant = json.loads(messages[2]["content"])
    except Exception as exc:
        return [f"line {line}: assistant.content invalid JSON: {exc}"]
    if has_key(assistant, "cause"):
        issues.append(f"line {line}: forbidden cause field")
    meta = row.get("meta") or {}
    player = meta.get("selected_player")
    if not player:
        issues.append(f"line {line}: missing selected_player")
    for block_name in REQUIRED_BLOCKS:
        block = assistant.get(block_name)
        if not isinstance(block, dict):
            issues.append(f"line {line}: missing {block_name}")
            continue
        for field in REQUIRED_BLOCK_FIELDS:
            if not block.get(field):
                issues.append(f"line {line}: {block_name}.{field} empty")
        refs = block.get("evidence_refs")
        if not isinstance(refs, list):
            issues.append(f"line {line}: {block_name}.evidence_refs must be list")
    personal = assistant.get("selected_player_advice") or {}
    personal_text = "\n".join(iter_text(personal))
    if player and player not in personal_text:
        issues.append(f"line {line}: selected player missing from personal advice")
    refs = personal.get("evidence_refs") or []
    if player and not any(player in str(ref) for ref in refs):
        issues.append(f"line {line}: personal advice lacks selected-player evidence ref")
    all_text = "\n".join(iter_text({"assistant": assistant, "user": messages[1].get("content", "")}))
    for banned in TEMPLATE_BANS:
        if banned in all_text:
            issues.append(f"line {line}: template banned phrase {banned}")
    for regex in HIDDEN_LEAK_REGEXES:
        if regex.search(all_text):
            issues.append(f"line {line}: hidden truth leak pattern {regex.pattern}")
    stripped_personal = personal_text.replace("不是看他下一轮", "").replace("不是讨论他下一轮", "")
    if meta.get("game_id") == "rs_seed_9p_standard" and player == "P7" and (
        "下一轮 P7" in stripped_personal or "P7 下一轮" in stripped_personal
    ):
        issues.append(f"line {line}: 9p P7 night-dead advice mentions next round")
    if meta.get("game_id") == "rs_seed_9p_standard" and player == "P7" and "压力票" in personal_text:
        issues.append(f"line {line}: 9p P7 may treat sheriff support vote as pressure vote")
    good_text = "\n".join(iter_text(assistant.get("good_faction_advice") or {}))
    wolf_text = "\n".join(iter_text(assistant.get("wolf_faction_advice") or {}))
    if good_text == wolf_text or len(set(good_text) ^ set(wolf_text)) < 10:
        issues.append(f"line {line}: good/wolf faction advice too similar")
    return issues


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/sft/exports/wolflens_sft_standard_v1.jsonl")
    args = parser.parse_args()
    path = Path(args.input)
    if not path.is_absolute():
        path = ROOT / path
    rows = load_jsonl(path)
    issues: list[str] = []
    for row in rows:
        issues.extend(validate_row(row))
    board_counts = Counter(row.get("meta", {}).get("game_id") for row in rows)
    selected_players = {row.get("meta", {}).get("selected_player") for row in rows}
    selected_cases = {(row.get("meta", {}).get("game_id"), row.get("meta", {}).get("selected_player")) for row in rows}
    is_agent_v1 = "agent_v1" in path.name
    if is_agent_v1:
        if len(rows) < 60:
            issues.append(f"agent_v1 SFT row count must be >=60, got {len(rows)}")
    elif len(rows) != 27:
        issues.append(f"SFT row count must be 27, got {len(rows)}")
    if not {"rs_seed_6p_standard", "rs_seed_9p_standard", "rs_seed_12p_standard"}.issubset(board_counts):
        issues.append("6p/9p/12p coverage missing")
    if len(selected_cases) < 20:
        issues.append(f"game/player coverage too small: {len(selected_cases)}")
    stem = path.stem
    train = path.with_name(f"{stem}_train.jsonl")
    eval_path = path.with_name(f"{stem}_eval.jsonl")
    if train.exists() and eval_path.exists():
        train_rows = load_jsonl(train)
        eval_rows = load_jsonl(eval_path)
        if is_agent_v1:
            if len(train_rows) + len(eval_rows) != len(rows) or not train_rows or not eval_rows:
                issues.append(f"agent_v1 split count mismatch train={len(train_rows)} eval={len(eval_rows)} total={len(rows)}")
        elif len(train_rows) != 21 or len(eval_rows) != 6:
            issues.append(f"split count mismatch train={len(train_rows)} eval={len(eval_rows)}")
    else:
        issues.append("split files missing")
    report = {
        "status": "ok" if not issues else "failed",
        "input": str(path),
        "rows": len(rows),
        "by_game": board_counts,
        "selected_players": len(selected_players),
        "selected_cases": len(selected_cases),
        "issues": issues,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
