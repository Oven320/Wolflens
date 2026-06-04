from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
GAMES_DIR = ROOT / "data" / "games_gold_v1"
EXAMPLES_DIR = ROOT / "data" / "examples_gold_v1"
SOURCES_PATH = ROOT / "data" / "curation" / "real_full_game_sources.jsonl"
OUT_PATH = ROOT / "data" / "curation" / "gold_v1_human_review.jsonl"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_sources() -> dict[str, dict[str, Any]]:
    if not SOURCES_PATH.exists():
        return {}
    rows = [json.loads(line) for line in SOURCES_PATH.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    return {str(row.get("source_id")): row for row in rows}


def has_complete_hidden_truth(game: dict[str, Any]) -> bool:
    hidden = game.get("hidden_truth", {})
    identities = hidden.get("identities", {})
    if set(identities) != set(game.get("players", [])):
        return False
    return bool(hidden.get("night_actions"))


def has_complete_night_actions(game: dict[str, Any]) -> bool:
    night_ids = [phase.get("phase_id") for phase in game.get("phases", []) if phase.get("phase_type") == "night"]
    actions = {row.get("phase_id"): row for row in game.get("hidden_truth", {}).get("night_actions", [])}
    for phase_id in night_ids:
        action = actions.get(phase_id)
        if not action:
            return False
        if "wolf_kill" not in action or "night_result_public" not in action:
            return False
        if "seer_check" not in action:
            return False
        if any("女巫" in role for role in game.get("hidden_truth", {}).get("identities", {}).values()) and "witch_action" not in action:
            return False
    return True


def no_template_speech(game: dict[str, Any]) -> bool:
    forbidden = (
        "前面几个人的打点里",
        "提醒大家别急着裸推",
        "更关注谁在顺着场上压力走",
        "对关键追问没有给出可验证的回答",
        "保留站边，看票型",
    )
    text = game.get("public_text", "")
    return not any(item in text for item in forbidden)


def rule_consistent(game: dict[str, Any]) -> bool:
    if "白狼王" not in "".join(game.get("hidden_truth", {}).get("identities", {}).values()):
        return True
    rule = game.get("board_rule_notes", {}).get("white_wolf_king", {})
    if rule.get("can_take_on_self_explode") is not True:
        return False
    if rule.get("can_take_when_exiled") is not False:
        return False
    if "被放逐后发动技能带走" in game.get("public_text", ""):
        return False
    return True


def review_game(game: dict[str, Any]) -> dict[str, Any]:
    source_type = str(game.get("source_type", "manual_test_case"))
    complete_hidden = has_complete_hidden_truth(game)
    complete_actions = has_complete_night_actions(game)
    template_free = no_template_speech(game)
    consistent = rule_consistent(game)
    issues: list[str] = []
    if source_type == "manual_test_case":
        issues.append("manual_test_case is not real gold and requires human rewrite before training")
    if source_type == "real_inspired_rewrite":
        issues.append("source is a broad index/inspiration, not a verified full game with identity table, votes, night actions, and transcript")
    if not complete_hidden:
        issues.append("hidden_truth incomplete")
    if not complete_actions:
        issues.append("night_actions incomplete")
    if not template_free:
        issues.append("template speech detected")
    if not consistent:
        issues.append("rule inconsistency detected")
    grade = "B"
    dataset_use = "ui_test_only"
    if not complete_hidden or not complete_actions or not template_free or not consistent:
        grade = "C"
        dataset_use = "reject"
    return {
        "game_id": game.get("game_id", ""),
        "grade": grade,
        "dataset_use": dataset_use,
        "winner": game.get("game_result", {}).get("winner", "unknown"),
        "source_truth_level": source_type,
        "has_complete_hidden_truth": complete_hidden,
        "has_complete_night_actions": complete_actions,
        "speech_realistic": False,
        "no_template_speech": template_free,
        "rule_consistent": consistent,
        "main_issues": issues,
        "fix_required": True,
    }


def review_example(example: dict[str, Any]) -> dict[str, Any]:
    return {
        "game_id": example.get("game_id", ""),
        "grade": "B",
        "dataset_use": "ui_test_only",
        "winner": "unknown",
        "source_truth_level": "ExampleInput",
        "has_complete_hidden_truth": False,
        "has_complete_night_actions": False,
        "speech_realistic": False,
        "no_template_speech": no_template_speech(example),
        "rule_consistent": True,
        "main_issues": ["ExampleInput is public-text-only UI input and cannot be gold_train"],
        "fix_required": True,
    }


def run() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for path in sorted(GAMES_DIR.glob("*.json")):
        rows.append(review_game(read_json(path)))
    for path in sorted(EXAMPLES_DIR.glob("*.json")):
        if path.name == "example_cursor.json":
            continue
        rows.append(review_example(read_json(path)))
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["grade"]] = counts.get(row["grade"], 0) + 1
    return {"review_file": str(OUT_PATH), "records": len(rows), "grade_counts": counts}


def main() -> None:
    print(json.dumps(run(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
