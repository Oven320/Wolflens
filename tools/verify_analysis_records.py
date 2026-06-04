from __future__ import annotations

import argparse
import json
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
REQUIRED_FIELDS = ("phenomenon", "analysis", "advice")
GENERIC_PHRASES = ("不要被带节奏", "制造混乱", "多看发言", "注意票型", "结合发言和票型", "保持清醒", "继续观察")
NO_SHERIFF_TERMS = ("上警", "警下", "警徽流", "警长归票", "警徽移交")
HIDDEN_TERMS = ("hidden_truth", "真实身份", "底牌", "狼刀", "守卫守", "女巫救", "夜里验出")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def load_analysis(path: Path) -> list[dict[str, Any]]:
    if path.is_file():
        return read_jsonl(path) if path.suffix == ".jsonl" else [read_json(path)]
    rows: list[dict[str, Any]] = []
    for item in sorted(path.glob("*.jsonl")):
        rows.extend(read_jsonl(item))
    for item in sorted(path.glob("*.json")):
        rows.append(read_json(item))
    return [row for row in rows if "analysis_id" in row]


def evidence_index(game: dict[str, Any]) -> set[str]:
    refs: set[str] = set()
    for phase in game.get("phases", []):
        phase_id = str(phase.get("phase_id", ""))
        if phase.get("public_events"):
            refs.add(f"{phase_id}:public_event")
        for speech in phase.get("speeches", []):
            refs.add(f"{phase_id}:speech:{speech.get('actor')}")
        for voter, target in phase.get("votes", {}).items():
            refs.add(f"{phase_id}:vote:{voter}->{target}")
        if phase.get("exile"):
            refs.add(f"{phase_id}:exile:{phase['exile'].get('player')}")
        for death in phase.get("public_deaths", []):
            refs.add(f"{phase_id}:death:{death.get('player')}")
    return refs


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


def player_related_ref(ref: str, player: str) -> bool:
    return (
        f":speech:{player}" in ref
        or f":vote:{player}->" in ref
        or f"->{player}" in ref
        or f":exile:{player}" in ref
        or f":death:{player}" in ref
    )


def verify_record(row: dict[str, Any], game: dict[str, Any], refs: set[str]) -> list[str]:
    issues: list[str] = []
    game_id = row.get("game_id", "")
    player = str(row.get("selected_player", ""))
    if player not in game.get("players", []):
        issues.append("selected_player_not_in_game")
    evidence_refs = row.get("evidence_refs") or []
    if not evidence_refs:
        issues.append("missing_evidence_refs")
    for ref in evidence_refs:
        if ref not in refs:
            issues.append(f"unknown_evidence_ref:{ref}")
    if evidence_refs and not any(player_related_ref(str(ref), player) for ref in evidence_refs):
        issues.append("no_player_related_evidence_ref")
    for block_name in REQUIRED_BLOCKS:
        block = row.get(block_name)
        if not isinstance(block, dict):
            issues.append(f"missing_block:{block_name}")
            continue
        for field in REQUIRED_FIELDS:
            text = str(block.get(field, "")).strip()
            if not text:
                issues.append(f"empty:{block_name}.{field}")
            if text in GENERIC_PHRASES or (len(text) < 80 and any(phrase in text for phrase in GENERIC_PHRASES)):
                issues.append(f"generic:{block_name}.{field}")
    selected_text = json.dumps(row.get("selected_player_advice", {}), ensure_ascii=False)
    if player and player not in selected_text:
        issues.append("selected_player_advice_missing_player_id")
    if has_cause(row):
        issues.append("forbidden_cause_field")
    good_text = flatten_text(row.get("good_faction_advice", {}))
    wolf_text = flatten_text(row.get("wolf_faction_advice", {}))
    if similarity(good_text, wolf_text) >= 0.72:
        issues.append("good_wolf_advice_too_similar")
    all_text = flatten_text(row)
    if not game.get("has_sheriff") and any(term in all_text for term in NO_SHERIFF_TERMS):
        issues.append("sheriff_terms_in_no_sheriff_game")
    for term in HIDDEN_TERMS:
        if term in all_text:
            issues.append(f"hidden_truth_reference:{term}")
    quality = row.get("quality") or {}
    if quality.get("evidence_grounded") is not True:
        issues.append("quality_evidence_grounded_not_true")
    return [f"{game_id}:{issue}" for issue in issues]


def run(analysis_dir: Path, games_dir: Path) -> dict[str, Any]:
    games = {read_json(path)["game_id"]: read_json(path) for path in games_dir.glob("*.json")}
    all_refs = {game_id: evidence_index(game) for game_id, game in games.items()}
    rows = load_analysis(analysis_dir)
    problems: list[str] = []
    for row in rows:
        game_id = row.get("game_id")
        game = games.get(game_id)
        if not game:
            problems.append(f"{game_id}:game_not_found")
            continue
        problems.extend(verify_record(row, game, all_refs[game_id]))
    if problems:
        raise ValueError("analysis validation failed:\n" + "\n".join(problems))
    return {
        "status": "ok",
        "analysis_records": len(rows),
        "human_reviewed": sum(bool((row.get("quality") or {}).get("human_reviewed")) for row in rows),
        "critic_passed": sum(bool((row.get("quality") or {}).get("critic_passed") or row.get("critic_passed")) for row in rows),
        "teacher_reviewed": sum(bool((row.get("quality") or {}).get("teacher_reviewed") or row.get("teacher_reviewed")) for row in rows),
        "bootstrap_usable_for_sft": sum(
            bool((row.get("quality") or {}).get("bootstrap_usable_for_sft") or row.get("bootstrap_usable_for_sft"))
            for row in rows
        ),
        "usable_for_sft": sum(bool((row.get("quality") or {}).get("usable_for_sft")) for row in rows),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--analysis-dir", required=True)
    parser.add_argument("--games-dir", required=True)
    args = parser.parse_args()
    print(json.dumps(run(ROOT / args.analysis_dir, ROOT / args.games_dir), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
