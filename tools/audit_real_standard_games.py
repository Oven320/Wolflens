"""Audit conservative standard GameRecords."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path


ALLOWED_BOARD_TYPES = {"6p_standard": 6, "9p_standard": 9, "12p_standard": 12}
HIDDEN_LEAK_REGEXES = [
    re.compile(r"(真实|实际|隐藏|夜间行动)[^。；\n]{0,12}(狼人|狼队|狼)\s*(刀|击杀)\s*P\d+"),
    re.compile(r"守卫\s*(守|守护|空守|自守)\s*P\d+"),
    re.compile(r"女巫\s*(救|解药救)\s*P\d+"),
    re.compile(r"(真实身份|身份真相|夜间行动真相)"),
]


def _load_games(root: Path) -> list[dict]:
    game_dir = root / "game_records"
    games = []
    for path in sorted(game_dir.glob("*.json")):
        game = json.loads(path.read_text(encoding="utf-8"))
        game["_path"] = str(path)
        games.append(game)
    return games


def _audit_game(game: dict) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    board_type = game.get("board_type")
    players = game.get("players") or []
    if game.get("record_type") != "GameRecord":
        errors.append("record_type_not_GameRecord")
    if board_type not in ALLOWED_BOARD_TYPES:
        errors.append("unsupported_board_type")
    elif len(players) != ALLOWED_BOARD_TYPES[board_type]:
        errors.append("player_count_mismatch")
    if game.get("source_level") != "human_supervised_seed":
        warnings.append("non_seed_source_requires_manual_trace")
    if not game.get("public_text"):
        errors.append("missing_public_text")
    if not game.get("phases"):
        errors.append("missing_phases")
    if game.get("win_condition") not in {"kill_side", "kill_all"}:
        errors.append("invalid_win_condition")
    if not isinstance(game.get("has_sheriff"), bool):
        errors.append("invalid_has_sheriff")
    if game.get("truth_completeness") != "complete":
        warnings.append("hidden_truth_incomplete_not_full_gold")
    text = game.get("public_text", "")
    leaks = [regex.pattern for regex in HIDDEN_LEAK_REGEXES if regex.search(text)]
    if leaks:
        errors.append("public_text_hidden_truth_leak:" + ",".join(leaks))
    for player in re.findall(r"P\d+", text):
        if player not in players:
            warnings.append(f"public_text_mentions_non_roster_player:{player}")
            break
    facts = game.get("public_facts", {})
    for vote_round in facts.get("key_votes", []):
        votes = vote_round.get("votes")
        if isinstance(votes, dict):
            invalid = [p for p in list(votes) + list(votes.values()) if p and p not in players]
            if invalid:
                errors.append("vote_mentions_non_roster_player")
                break
    passed = not errors
    return {
        "game_id": game.get("game_id"),
        "path": game.get("_path"),
        "board_type": board_type,
        "source_level": game.get("source_level"),
        "truth_completeness": game.get("truth_completeness"),
        "passed": passed,
        "errors": errors,
        "warnings": sorted(set(warnings)),
        "audit_grade": "seed_pretrain_check" if passed else "reject",
        "dataset_use": "pretrain_human_review_seed" if passed else "reject",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="data/real_standard_games_v1")
    parser.add_argument("--out", default="data/real_standard_games_v1/audits/game_audit_report.json")
    args = parser.parse_args()

    root = Path(args.root)
    games = _load_games(root)
    rows = [_audit_game(game) for game in games]
    report = {
        "status": "ok" if all(row["passed"] for row in rows) else "failed",
        "total_games": len(rows),
        "passed_games": sum(1 for row in rows if row["passed"]),
        "failed_games": sum(1 for row in rows if not row["passed"]),
        "by_board_type": Counter(row["board_type"] for row in rows),
        "by_source_level": Counter(row["source_level"] for row in rows),
        "rows": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    if report["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
