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

GAMES_DIR = ROOT / "data" / "games"
EXAMPLES_DIR = ROOT / "data" / "examples"
ANALYSIS_DIR = ROOT / "data" / "analysis"
SFT_EXPORTS_DIR = ROOT / "data" / "sft" / "exports"

HIDDEN_PATTERNS = (
    r"狼人(?:选择)?刀\s*P\d+",
    r"狼刀\s*P\d+",
    r"守卫(?:守|守护)\s*P\d+",
    r"女巫(?:救|毒)\s*P\d+",
    r"真实身份",
    r"底牌(?:是|为)",
)
FORBIDDEN_EXAMPLE_KEYS = {"messages", "assistant", "assistant_answer", "hidden_truth", "hidden_truth_for_dataset_construction"}


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def game_paths() -> list[Path]:
    return sorted(GAMES_DIR.glob("*.json"))


def public_text_leaks_hidden(text: str) -> list[str]:
    return [pattern for pattern in HIDDEN_PATTERNS if re.search(pattern, text)]


def alive_players_before_phase(players: list[str], phases: list[dict[str, Any]], phase_id: str) -> set[str]:
    alive = set(players)
    for phase in phases:
        if phase.get("phase_id") == phase_id:
            return alive
        for event in phase.get("public_events", []):
            if event.get("type") in {"exile", "death", "skill_death"} and event.get("target"):
                alive.discard(str(event["target"]))
    return alive


def validate_game_record(game: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if game.get("record_type") != "GameRecord":
        issues.append("record_type_not_GameRecord")
    players = [str(player) for player in game.get("players", [])]
    if len(players) != len(set(players)):
        issues.append("duplicate_players")
    if not players:
        issues.append("missing_players")
    if not game.get("board_config"):
        issues.append("missing_board_config")
    if game.get("win_condition") not in {"kill_side", "kill_all"}:
        issues.append("invalid_win_condition")
    if not isinstance(game.get("has_sheriff"), bool):
        issues.append("invalid_has_sheriff")
    public_text = str(game.get("public_text", ""))
    for pattern in public_text_leaks_hidden(public_text):
        issues.append(f"public_text_hidden_leak:{pattern}")
    phases = game.get("phases") or []
    dead_seen: set[str] = set()
    for phase in phases:
        phase_id = str(phase.get("phase_id", ""))
        events = phase.get("public_events") or []
        day = phase_id.startswith("D")
        if day:
            alive = alive_players_before_phase(players, phases, phase_id)
            speakers = {str(event.get("actor")) for event in events if event.get("type") == "speech"}
            coverage = len(speakers & alive) / max(1, len(alive))
            if coverage < 0.8:
                issues.append(f"speech_coverage_low:{phase_id}:{coverage:.2f}")
            vote_events = [event for event in events if event.get("type") == "vote"]
            if not vote_events:
                issues.append(f"missing_vote:{phase_id}")
            for vote in vote_events:
                voters = set(str(player) for player in (vote.get("votes") or {}).keys())
                if voters != alive:
                    issues.append(f"vote_coverage_mismatch:{phase_id}")
        for event in events:
            if event.get("type") in {"exile", "death", "skill_death"}:
                target = str(event.get("target", ""))
                if target not in players:
                    issues.append(f"death_unknown_player:{target}")
                if target in dead_seen:
                    issues.append(f"duplicate_death:{target}")
                dead_seen.add(target)
                if event.get("type") == "exile" and not event.get("last_words"):
                    issues.append(f"missing_last_words:{target}")
    mentioned = {item.upper() for item in re.findall(r"(?<![A-Za-z0-9_])P\d+(?![A-Za-z0-9_])", public_text)}
    extra = mentioned - set(players)
    if extra:
        issues.append(f"player_count_inconsistent:{','.join(sorted(extra))}")
    return issues


def example_from_game(game: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_type": "ExampleInput",
        "schema_version": "wolflens_data_v1",
        "example_id": f"example_{game['game_id']}",
        "game_id": game["game_id"],
        "title": game["title"],
        "board_config": game["board_config"],
        "win_condition": game["win_condition"],
        "has_sheriff": game["has_sheriff"],
        "players": game["players"],
        "selected_player": game["players"][0],
        "public_text": game["public_text"],
        "source_type": game["source_type"],
        "source_usage_note": game["source_usage_note"],
    }


def validate_example(example: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if example.get("record_type") != "ExampleInput":
        issues.append("record_type_not_ExampleInput")
    leaked_keys = FORBIDDEN_EXAMPLE_KEYS.intersection(example)
    if leaked_keys:
        issues.append(f"forbidden_example_keys:{','.join(sorted(leaked_keys))}")
    public_text = str(example.get("public_text", ""))
    if not public_text:
        issues.append("missing_public_text")
    for pattern in public_text_leaks_hidden(public_text):
        issues.append(f"public_text_hidden_leak:{pattern}")
    return issues


def generate_examples() -> list[Path]:
    written: list[Path] = []
    for path in game_paths():
        game = read_json(path)
        output = EXAMPLES_DIR / f"{game['game_id']}.json"
        write_json(output, example_from_game(game))
        written.append(output)
    return written


def validate_all() -> dict[str, Any]:
    problems: dict[str, list[str]] = {}
    for folder in (GAMES_DIR, ANALYSIS_DIR, SFT_EXPORTS_DIR, EXAMPLES_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    for path in game_paths():
        issues = validate_game_record(read_json(path))
        if issues:
            problems[str(path)] = issues
    example_paths = sorted(path for path in EXAMPLES_DIR.glob("*.json") if path.name != "example_cursor.json")
    for path in example_paths:
        issues = validate_example(read_json(path))
        if issues:
            problems[str(path)] = issues
    if len(game_paths()) < 5:
        problems[str(GAMES_DIR)] = [f"expected_at_least_5_game_records:{len(game_paths())}"]
    if len(example_paths) < 5:
        problems[str(EXAMPLES_DIR)] = [f"expected_at_least_5_examples:{len(example_paths)}"]
    if problems:
        raise ValueError(json.dumps(problems, ensure_ascii=False, indent=2))
    return {"game_records": len(game_paths()), "examples": len(example_paths)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate WolfLens data architecture boundaries.")
    parser.add_argument("--generate-examples", action="store_true", help="derive public-only data/examples from GameRecord files")
    args = parser.parse_args()
    if args.generate_examples:
        written = generate_examples()
        print(f"generated {len(written)} example input(s) -> {EXAMPLES_DIR}")
    stats = validate_all()
    print(json.dumps({"status": "ok", **stats}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
