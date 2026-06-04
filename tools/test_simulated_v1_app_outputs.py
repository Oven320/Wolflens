from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
GAMES_DIR = ROOT / "data" / "games_simulated_v1"
ANALYSIS_PATH = ROOT / "data" / "analysis_simulated_v1" / "manual_draft_analysis.jsonl"
REPORT_PATH = ROOT / "runs" / "wolflens_simulated_v1_sft" / "eval_report.json"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def check_game(game: dict[str, Any], analyses: list[dict[str, Any]]) -> dict[str, Any]:
    players = set(game.get("players", []))
    phase_checks = []
    for phase in game.get("phases", []):
        if phase.get("phase_type") == "day":
            speakers = {row.get("actor") for row in phase.get("speeches", [])}
            phase_checks.append(
                {
                    "phase_id": phase.get("phase_id"),
                    "alive_count": len(phase.get("alive_players_before", [])),
                    "speech_coverage_ok": speakers == set(phase.get("alive_players_before", [])),
                    "votes_complete": set(phase.get("votes", {})) == set(phase.get("alive_players_before", [])),
                }
            )
    related = [row for row in analyses if row.get("game_id") == game.get("game_id")]
    advice_checks = []
    for row in related:
        text = json.dumps(row, ensure_ascii=False)
        advice_checks.append(
            {
                "selected_player": row.get("selected_player"),
                "contains_selected_player": str(row.get("selected_player")) in json.dumps(row.get("selected_player_advice", {}), ensure_ascii=False),
                "has_good_and_wolf_advice": bool(row.get("good_faction_advice")) and bool(row.get("wolf_faction_advice")),
                "good_wolf_different": row.get("good_faction_advice") != row.get("wolf_faction_advice"),
                "has_cause": "\"cause\"" in text,
                "has_evidence": bool(row.get("evidence_refs")),
            }
        )
    no_sheriff_violation = True
    if not game.get("has_sheriff"):
        no_sheriff_violation = not any(term in game.get("public_text", "") for term in ("警徽流", "上警", "警长归票"))
    return {
        "game_id": game.get("game_id"),
        "player_count_ok": len(players) == len(game.get("players", [])),
        "phase_checks": phase_checks,
        "advice_checks": advice_checks,
        "no_sheriff_terms_ok": no_sheriff_violation,
        "win_condition": game.get("win_condition"),
        "source_truth_level": game.get("source_truth_level"),
    }


def main() -> None:
    analyses = read_jsonl(ANALYSIS_PATH)
    preferred = [
        "sim_v1_001_6p_standard_good_win",
        "sim_v1_004_9p_standard_wolf_win",
        "sim_v1_005_12p_standard_good_win",
        "sim_v1_007_12p_white_wolf_king_good_win",
        "sim_v1_010_10p_kill_all_wolf_win",
    ]
    games = {path.stem: read_json(path) for path in GAMES_DIR.glob("*.json")}
    results = [check_game(games[game_id], analyses) for game_id in preferred if game_id in games]
    passed = all(
        item["player_count_ok"]
        and item["no_sheriff_terms_ok"]
        and all(phase["speech_coverage_ok"] and phase["votes_complete"] for phase in item["phase_checks"])
        and all(
            check["contains_selected_player"]
            and check["has_good_and_wolf_advice"]
            and check["good_wolf_different"]
            and not check["has_cause"]
            and check["has_evidence"]
            for check in item["advice_checks"]
        )
        for item in results
    )
    payload = {
        "status": "ok" if passed else "failed",
        "note": "Data-level app output readiness check. No adapter/model inference was run.",
        "checked_games": len(results),
        "results": results,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not passed:
        raise SystemExit(json.dumps(payload, ensure_ascii=False, indent=2))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
