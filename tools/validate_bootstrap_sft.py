from __future__ import annotations

import argparse
import json
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
NO_SHERIFF_TERMS = ("上警", "警下", "警徽流", "警长归票", "警徽移交")


def has_cause(value: Any) -> bool:
    if isinstance(value, dict):
        return "cause" in value or any(has_cause(item) for item in value.values())
    if isinstance(value, list):
        return any(has_cause(item) for item in value)
    return False


def flatten_text(value: Any) -> str:
    if isinstance(value, dict):
        return " ".join(flatten_text(item) for item in value.values())
    if isinstance(value, list):
        return " ".join(flatten_text(item) for item in value)
    return str(value)


def similarity(left: str, right: str) -> float:
    left = "".join(str(left).split())
    right = "".join(str(right).split())
    if not left or not right:
        return 0.0
    return SequenceMatcher(None, left, right).ratio()


def load_rows(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    rows: list[dict[str, Any]] = []
    issues: list[str] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            issues.append(f"line {line_no}: invalid JSON: {exc}")
            continue
        rows.append(row)
        messages = row.get("messages")
        if not isinstance(messages, list) or [item.get("role") for item in messages] != ["system", "user", "assistant"]:
            issues.append(f"line {line_no}: messages must be system/user/assistant")
            continue
        try:
            assistant = json.loads(messages[2]["content"])
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            issues.append(f"line {line_no}: assistant.content invalid JSON: {exc}")
            continue
        if has_cause(row) or has_cause(assistant):
            issues.append(f"line {line_no}: forbidden cause field")
        for block_name in REQUIRED_BLOCKS:
            block = assistant.get(block_name)
            if not isinstance(block, dict):
                issues.append(f"line {line_no}: missing {block_name}")
                continue
            for field in ("phenomenon", "analysis", "advice", "evidence_refs"):
                if not block.get(field):
                    issues.append(f"line {line_no}: empty {block_name}.{field}")
        good = flatten_text(assistant.get("good_faction_advice", {}))
        wolf = flatten_text(assistant.get("wolf_faction_advice", {}))
        if similarity(good, wolf) >= 0.72:
            issues.append(f"line {line_no}: good/wolf faction advice too similar")
        meta = row.get("meta") or {}
        if meta.get("has_sheriff") is False and any(term in flatten_text(assistant) for term in NO_SHERIFF_TERMS):
            issues.append(f"line {line_no}: sheriff term in no-sheriff sample")
        for field in ("source_truth_level", "manual_labeled", "chatgpt_web_labeled", "human_reviewed", "critic_passed", "bootstrap_usable_for_sft"):
            if field not in meta:
                issues.append(f"line {line_no}: missing meta.{field}")
    return rows, issues


def run(path: Path) -> dict[str, Any]:
    rows, issues = load_rows(path)
    if len(rows) < 30:
        issues.append(f"SFT rows must be >=30, got {len(rows)}")
    if "bootstrap_v2" in path.name and len(rows) != 60:
        issues.append(f"bootstrap_v2 SFT rows must be 60, got {len(rows)}")
    selected_players = {str((row.get("meta") or {}).get("selected_player")) for row in rows}
    if len(selected_players) < 5:
        issues.append(f"selected_player coverage too low: {len(selected_players)}")
    winners = set()
    for row in rows:
        hidden = (row.get("meta") or {}).get("hidden_truth_for_dataset_construction") or {}
        result = hidden.get("full_result") or {}
        if result.get("winner"):
            winners.add(result["winner"])
    if not {"good", "wolf"}.issubset(winners):
        issues.append(f"winner coverage must include good and wolf, got {sorted(winners)}")
    boards = {str((row.get("meta") or {}).get("board_config", "")) for row in rows}
    required_board_terms = ("6人", "9人", "12人", "白狼王", "屠城")
    for term in required_board_terms:
        if not any(term in board for board in boards):
            issues.append(f"missing board coverage: {term}")
    versions = {str((row.get("meta") or {}).get("bootstrap_version", "")) for row in rows}
    if "bootstrap_v2" in path.name and versions != {"bootstrap_v1", "bootstrap_v2"}:
        issues.append(f"bootstrap_version coverage invalid: {sorted(versions)}")
    payload = {
        "status": "ok" if not issues else "failed",
        "rows": len(rows),
        "selected_player_count": len(selected_players),
        "winners": sorted(winners),
        "issues": issues,
    }
    if issues:
        raise ValueError(json.dumps(payload, ensure_ascii=False, indent=2))
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default="data/sft/exports/wolflens_sft_bootstrap_v1.jsonl")
    parser.add_argument("--input", dest="input_path", default=None, help="alias for --path")
    args = parser.parse_args()
    path = args.input_path or args.path
    print(json.dumps(run(ROOT / path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
