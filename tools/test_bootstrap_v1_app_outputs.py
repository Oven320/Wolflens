from __future__ import annotations

import json
from pathlib import Path
import sys
from difflib import SequenceMatcher
import argparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

GAMES_DIR = ROOT / "data" / "games_bootstrap_v1"
ANALYSIS_PATH = ROOT / "data" / "analysis_bootstrap_v1" / "analysis_records.approved.jsonl"
PENDING_PATH = ROOT / "data" / "analysis_bootstrap_v1" / "pending_annotation_tasks.jsonl"
DEFAULT_ADAPTER_CONFIG = ROOT / "models" / "wolflens_bootstrap_v1_lora" / "adapter_config.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def text_similarity(left: str, right: str) -> float:
    left = "".join(left.split())
    right = "".join(right.split())
    if not left or not right:
        return 0.0
    return SequenceMatcher(None, left, right).ratio()


def has_cause(value) -> bool:
    if isinstance(value, dict):
        return "cause" in value or any(has_cause(item) for item in value.values())
    if isinstance(value, list):
        return any(has_cause(item) for item in value)
    return False


def flatten(value) -> str:
    if isinstance(value, dict):
        return " ".join(flatten(item) for item in value.values())
    if isinstance(value, list):
        return " ".join(flatten(item) for item in value)
    return str(value)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-mode", default="base", choices=["base", "bootstrap_v1_sft", "bootstrap_v2_sft"])
    parser.add_argument("--adapter-path", default="models/wolflens_bootstrap_v1_lora")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    games_dir = GAMES_DIR
    analysis_path = ANALYSIS_PATH
    pending_path = PENDING_PATH
    preferred = [
        "boot_v1_001_6p_standard_good_win",
        "boot_v1_004_9p_standard_wolf_win",
        "boot_v1_005_12p_standard_good_win",
        "boot_v1_007_12p_white_wolf_king_good_win",
        "boot_v1_010_10p_kill_all_wolf_win",
    ]
    if args.model_mode == "bootstrap_v2_sft":
        games_dir = ROOT / "data" / "games_bootstrap_v2"
        analysis_path = ROOT / "data" / "analysis_bootstrap_v2" / "analysis_records.approved.jsonl"
        pending_path = ROOT / "data" / "analysis_bootstrap_v2" / "pending_annotation_tasks.jsonl"
        preferred = [
            "boot_v2_001_6p_standard_good_win",
            "boot_v2_004_9p_standard_wolf_win",
            "boot_v2_005_12p_standard_good_win",
            "boot_v2_007_12p_white_wolf_king_good_win",
            "boot_v2_010_10p_kill_all_wolf_win",
        ]
    adapter_config = (Path(args.adapter_path) if Path(args.adapter_path).is_absolute() else ROOT / args.adapter_path) / "adapter_config.json"
    report_path = Path(args.out) if args.out else ROOT / "runs" / "wolflens_bootstrap_v1_sft" / (
        "eval_report_after_train.json" if args.model_mode != "base" else "eval_report_base.json"
    )
    analyses = read_jsonl(analysis_path)
    pending = read_jsonl(pending_path)
    games = {path.stem: read_json(path) for path in games_dir.glob("*.json")}
    results = []
    for game_id in preferred:
        if game_id not in games:
            continue
        game = games[game_id]
        phase_checks = []
        for phase in game.get("phases", []):
            if phase.get("phase_type") == "day":
                speakers = {row.get("actor") for row in phase.get("speeches", [])}
                phase_checks.append(
                    {
                        "phase_id": phase.get("phase_id"),
                        "speech_coverage_ok": speakers == set(phase.get("alive_players_before", [])),
                        "votes_complete": set(phase.get("votes", {})) == set(phase.get("alive_players_before", [])),
                    }
                )
        no_sheriff_terms_ok = True if game.get("has_sheriff") else not any(term in game.get("public_text", "") for term in ("警徽流", "上警", "警长归票"))
        game_analyses = [row for row in analyses if row.get("game_id") == game_id]
        advice_checks = []
        for row in game_analyses:
            player = row.get("selected_player", "")
            personal = flatten(row.get("selected_player_advice", {}))
            good = flatten(row.get("good_faction_advice", {}))
            wolf = flatten(row.get("wolf_faction_advice", {}))
            advice_checks.append(
                {
                    "selected_player": player,
                    "personal_mentions_player": player in personal,
                    "faction_advice_distinct": text_similarity(good, wolf) < 0.72,
                    "no_cause": not has_cause(row),
                }
            )
        results.append(
            {
                "game_id": game_id,
                "player_count_ok": len(set(game.get("players", []))) == len(game.get("players", [])),
                "phase_checks": phase_checks,
                "approved_analysis_records": len(game_analyses),
                "pending_annotation_tasks": sum(1 for row in pending if row.get("game_id") == game_id),
                "no_sheriff_terms_ok": no_sheriff_terms_ok,
                "advice_checks": advice_checks,
                "source_truth_level": game.get("source_truth_level"),
            }
        )
    passed = all(
        row["player_count_ok"]
        and row["no_sheriff_terms_ok"]
        and row["approved_analysis_records"] >= 3
        and all(item["personal_mentions_player"] and item["faction_advice_distinct"] and item["no_cause"] for item in row["advice_checks"])
        and all(item["speech_coverage_ok"] and item["votes_complete"] for item in row["phase_checks"])
        for row in results
    )
    payload = {
        "status": "ok" if passed else "failed",
        "note": (
            "Bootstrap app data/advice readiness check in base mode; no adapter inference requested."
            if args.model_mode == "base"
            else (
                "Bootstrap app data/advice readiness check. Adapter inference was not run because adapter_config.json is missing."
                if not adapter_config.exists()
                else "Bootstrap app data/advice readiness check with adapter available."
            )
        ),
        "model_mode": args.model_mode,
        "adapter_exists": adapter_config.exists(),
        "adapter_path": str(adapter_config.parent),
        "checked_games": len(results),
        "results": results,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not passed:
        raise SystemExit(json.dumps(payload, ensure_ascii=False, indent=2))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
