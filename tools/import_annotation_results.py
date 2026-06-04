from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
REQUIRED_FIELDS = ("phenomenon", "analysis", "advice")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl_with_errors(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            errors.append({"file": str(path), "line": line_no, "error": str(exc)})
    return rows, errors


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows, errors = read_jsonl_with_errors(path)
    if errors:
        raise ValueError(json.dumps(errors, ensure_ascii=False, indent=2))
    return rows


def has_cause(value: Any) -> bool:
    if isinstance(value, dict):
        return "cause" in value or any(has_cause(item) for item in value.values())
    if isinstance(value, list):
        return any(has_cause(item) for item in value)
    return False


def validate_record(row: dict[str, Any], games: dict[str, dict[str, Any]], pending: dict[str, dict[str, Any]]) -> list[str]:
    issues: list[str] = []
    game_id = row.get("game_id")
    player = row.get("selected_player")
    if row.get("record_type") != "AnalysisRecord":
        issues.append("record_type_not_analysis_record")
    if game_id not in games:
        issues.append("game_id_not_found")
    elif player not in games[game_id].get("players", []):
        issues.append("selected_player_not_in_game")
    task_id = row.get("task_id")
    if task_id and pending and task_id not in pending:
        issues.append("task_id_not_found_in_pending")
    if has_cause(row):
        issues.append("forbidden_cause_field")
    for block_name in REQUIRED_BLOCKS:
        block = row.get(block_name)
        if not isinstance(block, dict):
            issues.append(f"missing_block:{block_name}")
            continue
        for field in REQUIRED_FIELDS:
            if not str(block.get(field, "")).strip():
                issues.append(f"empty:{block_name}.{field}")
    if not row.get("evidence_refs"):
        issues.append("missing_evidence_refs")
    return issues


def normalize_record(row: dict[str, Any], source_file: Path) -> dict[str, Any]:
    quality = dict(row.get("quality") or {})
    quality.setdefault("evidence_grounded", True)
    quality.setdefault("manual_labeled", True)
    quality.setdefault("chatgpt_web_labeled", True)
    quality["human_reviewed"] = False
    quality["critic_passed"] = False
    quality["bootstrap_usable_for_sft"] = False
    row["quality"] = quality
    row.setdefault("schema_version", "wolflens_analysis_v1")
    row.setdefault("analysis_id", f"analysis_{row.get('task_id') or row.get('game_id')}_{row.get('selected_player')}")
    row["manual_labeled"] = bool(quality.get("manual_labeled"))
    row["chatgpt_web_labeled"] = bool(quality.get("chatgpt_web_labeled"))
    row["human_reviewed"] = False
    row["critic_passed"] = False
    row["bootstrap_usable_for_sft"] = False
    row["annotation_source_file"] = source_file.name
    return row


def run(results_dir: Path, games_dir: Path, pending_path: Path, out: Path) -> dict[str, Any]:
    games = {read_json(path)["game_id"]: read_json(path) for path in games_dir.glob("*.json")}
    pending = {row["task_id"]: row for row in read_jsonl(pending_path)} if pending_path.exists() else {}
    files = sorted(results_dir.glob("*.jsonl")) if results_dir.exists() else []
    rows: list[dict[str, Any]] = []
    problems: list[dict[str, Any]] = []
    for file in files:
        file_rows, parse_errors = read_jsonl_with_errors(file)
        problems.extend({"issues": ["invalid_json"], **error} for error in parse_errors)
        for line_no, row in enumerate(file_rows, start=1):
            issues = validate_record(row, games, pending)
            if issues:
                problems.append({"file": str(file), "line": line_no, "issues": issues})
                continue
            rows.append(normalize_record(row, file))
    if problems:
        report = out.with_suffix(out.suffix + ".import_errors.json")
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(problems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        raise ValueError(f"annotation import failed: {len(problems)} bad rows. See {report}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + ("\n" if rows else ""), encoding="utf-8")
    return {"status": "ok", "files": len(files), "rows": len(rows), "out": str(out)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", dest="input_dir", help="alias for --results-dir")
    parser.add_argument("--results-dir", default="data/analysis_bootstrap_v1/annotation_results")
    parser.add_argument("--games-dir", default="data/games_bootstrap_v1")
    parser.add_argument("--pending", default="data/analysis_bootstrap_v1/pending_annotation_tasks.jsonl")
    parser.add_argument("--out", default="data/analysis_bootstrap_v1/analysis_records.jsonl")
    args = parser.parse_args()
    results_dir = args.input_dir or args.results_dir
    games_dir = args.games_dir
    pending = args.pending
    if "analysis_bootstrap_v2" in str(results_dir).replace("\\", "/") and args.games_dir == "data/games_bootstrap_v1":
        games_dir = "data/games_bootstrap_v2"
    if "analysis_bootstrap_v2" in str(results_dir).replace("\\", "/") and args.pending == "data/analysis_bootstrap_v1/pending_annotation_tasks.jsonl":
        pending = "data/analysis_bootstrap_v2/pending_annotation_tasks.jsonl"
    print(
        json.dumps(
            run(ROOT / results_dir, ROOT / games_dir, ROOT / pending, ROOT / args.out),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
