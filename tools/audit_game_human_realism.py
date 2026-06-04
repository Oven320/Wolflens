from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.verify_full_game_records import verify_game  # noqa: E402


STYLE_BANNED = (
    "前面几个人的打点里",
    "提醒大家别急着裸推",
    "更关注谁在顺着场上压力走",
    "对关键追问没有给出可验证的回答",
    "保留站边，看票型",
    "先听后面发言",
    "信息量不够",
)

STYLE_MARKERS = (
    "表水",
    "追问",
    "回应",
    "怀疑顺序",
    "理由",
    "压力",
    "回头看",
    "收束",
    "前置位",
    "后置位",
    "改口",
    "跟随",
    "解释",
)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def speech_texts(game: dict[str, Any]) -> list[str]:
    return [
        str(item.get("speech_summary", ""))
        for phase in game.get("phases", [])
        if phase.get("phase_type") == "day"
        for item in phase.get("speeches", [])
    ]


def has_repeated_template(texts: list[str]) -> bool:
    normalized: dict[str, int] = {}
    for text in texts:
        if any(phrase in text for phrase in STYLE_BANNED):
            return True
        key = re.sub(r"P\d+", "P?", re.sub(r"\s+", "", text))
        normalized[key] = normalized.get(key, 0) + 1
    repeated = sum(count for count in normalized.values() if count > 1)
    return bool(texts) and repeated / len(texts) > 0.12


def speech_is_natural(texts: list[str]) -> bool:
    if not texts:
        return False
    long_enough = sum(1 for text in texts if len(text) >= 24) / len(texts) >= 0.9
    marker_ratio = sum(1 for text in texts if any(marker in text for marker in STYLE_MARKERS)) / len(texts)
    return long_enough and marker_ratio >= 0.65 and not has_repeated_template(texts)


def issue_names(issues: list[dict[str, Any]]) -> list[str]:
    return [str(item.get("issue", "")) for item in issues]


def audit_game(game: dict[str, Any]) -> dict[str, Any]:
    issues = verify_game(game)
    names = issue_names(issues)
    texts = speech_texts(game)
    source_truth_level = str(game.get("source_truth_level", ""))
    hidden_truth_complete = not any("hidden_truth" in name or name.startswith("missing_") for name in names)
    phase_logic_valid = not any(
        token in name
        for name in names
        for token in ("alive_players", "death_", "record_type", "speech_order", "speech_coverage", "duplicate_death")
    )
    vote_logic_valid = not any("vote" in name for name in names)
    win_condition_valid = not any("win" in name or "kill_side" in name or "wolves_exiled" in name for name in names)
    public_hidden_separated = not any("hidden_leak" in name or "references_hidden" in name for name in names)
    speech_non_template = not has_repeated_template(texts)
    natural = speech_is_natural(texts)
    usable = all(
        [
            hidden_truth_complete,
            phase_logic_valid,
            vote_logic_valid,
            win_condition_valid,
            public_hidden_separated,
            speech_non_template,
            natural,
        ]
    )
    if usable and source_truth_level == "rule_simulated_full_game":
        grade = "S0_high"
    elif usable:
        grade = "A1"
    elif hidden_truth_complete and phase_logic_valid and vote_logic_valid and public_hidden_separated:
        grade = "S0_low" if source_truth_level == "rule_simulated_full_game" else "B"
    else:
        grade = "reject"
    return {
        "game_id": game.get("game_id", ""),
        "source_truth_level": source_truth_level,
        "human_realism_grade": grade,
        "speech_natural": natural,
        "speech_non_template": speech_non_template,
        "phase_logic_valid": phase_logic_valid,
        "vote_logic_valid": vote_logic_valid,
        "win_condition_valid": win_condition_valid,
        "hidden_truth_complete": hidden_truth_complete,
        "public_hidden_separated": public_hidden_separated,
        "winner": (game.get("game_result") or {}).get("winner", "unknown"),
        "main_issues": names[:20],
        "usable_for_annotation": usable,
    }


def run(games_dir: Path, out_path: Path) -> dict[str, Any]:
    rows = [audit_game(read_json(path)) for path in sorted(games_dir.glob("*.json"))]
    write_jsonl(out_path, rows)
    usable = sum(1 for row in rows if row["usable_for_annotation"])
    grades: dict[str, int] = {}
    for row in rows:
        grades[row["human_realism_grade"]] = grades.get(row["human_realism_grade"], 0) + 1
    return {"status": "ok", "games": len(rows), "usable_for_annotation": usable, "grades": grades, "out": str(out_path)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--games-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    games_dir = Path(args.games_dir)
    out_path = Path(args.out)
    if not games_dir.is_absolute():
        games_dir = ROOT / games_dir
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    print(json.dumps(run(games_dir, out_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
