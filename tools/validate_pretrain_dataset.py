"""Validate and export pretraining review candidates.

This is not an SFT exporter. It creates a conservative human-review candidate
file from audited GameRecords and ReferenceAnalysisDrafts.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _load_games(root: Path) -> dict[str, dict]:
    games = {}
    for path in sorted((root / "game_records").glob("*.json")):
        game = _load_json(path)
        games[game["game_id"]] = game
    return games


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="data/real_standard_games_v1")
    parser.add_argument("--out", default="data/real_standard_games_v1/exports_pretrain_check/pretrain_check_report.json")
    args = parser.parse_args()

    root = Path(args.root)
    export_dir = root / "exports_pretrain_check"
    export_dir.mkdir(parents=True, exist_ok=True)

    games = _load_games(root)
    drafts = _load_jsonl(root / "analysis_drafts" / "analysis_drafts.jsonl")
    game_audit_path = root / "audits" / "game_audit_report.json"
    template_audit_path = root / "audits" / "analysis_template_audit.json"
    game_audit = _load_json(game_audit_path) if game_audit_path.exists() else {}
    template_audit = _load_json(template_audit_path) if template_audit_path.exists() else {}

    passed_games = {
        row["game_id"]
        for row in game_audit.get("rows", [])
        if row.get("passed")
    } or set(games)
    blocked_drafts = {
        row.get("draft_id")
        for row in template_audit.get("rows", [])
        if not row.get("passed", False)
    }

    candidates = []
    drafts_by_game = defaultdict(int)
    for draft in drafts:
        game_id = draft.get("game_id")
        draft_id = draft.get("draft_id")
        if game_id not in passed_games or draft_id in blocked_drafts:
            continue
        game = games.get(game_id)
        if not game:
            continue
        drafts_by_game[game_id] += 1
        candidates.append(
            {
                "record_type": "PretrainCandidate",
                "schema_version": "pretrain_check_v1",
                "candidate_id": draft_id,
                "game_id": game_id,
                "board_type": game.get("board_type"),
                "source_level": game.get("source_level"),
                "truth_completeness": game.get("truth_completeness"),
                "selected_player": draft.get("selected_player"),
                "public_text_path": game.get("reference_assets", {}).get("input_path"),
                "game_record_path": str(root / "game_records" / f"{game_id}.json"),
                "analysis_draft": {
                    "selected_player_advice": draft.get("selected_player_advice"),
                    "good_faction_advice": draft.get("good_faction_advice"),
                    "wolf_faction_advice": draft.get("wolf_faction_advice"),
                    "review_summary": draft.get("review_summary"),
                    "quality_flags": draft.get("quality_flags", []),
                },
                "human_reviewed": False,
                "usable_for_sft": False,
                "candidate_status": "needs_human_review",
            }
        )

    candidates_path = export_dir / "pretrain_candidates.jsonl"
    with candidates_path.open("w", encoding="utf-8") as f:
        for row in candidates:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    report = {
        "status": "ok",
        "note": "Candidates are for human pretraining review only; usable_for_sft remains false.",
        "game_records_total": len(games),
        "passed_game_records": len(passed_games),
        "analysis_drafts_total": len(drafts),
        "blocked_analysis_drafts": len(blocked_drafts),
        "pretrain_candidates": len(candidates),
        "candidate_games": len(set(row["game_id"] for row in candidates)),
        "drafts_by_game": dict(drafts_by_game),
        "by_board_type": Counter(row["board_type"] for row in candidates),
        "by_source_level": Counter(row["source_level"] for row in candidates),
        "truth_completeness": Counter(row["truth_completeness"] for row in candidates),
        "blocked_records_path": str(export_dir / "blocked_records.jsonl"),
        "pretrain_candidates_path": str(candidates_path),
        "enough_for_human_review": bool(candidates),
        "enough_for_training": False,
        "gaps": [
            "No new externally verified complete 6p/9p/12p GameRecords yet.",
            "Seed records are partial hidden-truth review cases, not formal full-gold reasoning records.",
            "Need manual extraction from source leads before expanding beyond the three seeds.",
        ],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
