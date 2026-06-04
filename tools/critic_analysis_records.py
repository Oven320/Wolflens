from __future__ import annotations

import argparse
import json
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path
import re
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
REQUIRED_FIELDS = ("phenomenon", "analysis", "advice")
GENERIC_PHRASES = (
    "不要被带节奏",
    "制造混乱",
    "多看发言",
    "注意票型",
    "结合发言和票型",
    "保持清醒",
    "找出问题",
    "继续观察",
)
NO_SHERIFF_TERMS = ("上警", "警下", "警徽流", "警长归票", "警徽移交")
HIDDEN_TERMS = ("hidden_truth", "真实身份", "底牌", "狼刀", "守卫守", "女巫救", "夜里验出")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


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


def player_related_ref(ref: str, player: str) -> bool:
    return (
        f":speech:{player}" in ref
        or f":vote:{player}->" in ref
        or f"->{player}" in ref
        or f":exile:{player}" in ref
        or f":death:{player}" in ref
    )


def repeated_phrase_issues(text: str) -> list[str]:
    issues: list[str] = []
    for phrase in GENERIC_PHRASES:
        if text.count(phrase) > 1:
            issues.append(f"repeated_generic_phrase:{phrase}")
        elif phrase in text and len(text) < 120:
            issues.append(f"generic_short_advice:{phrase}")
    return issues


def critic_one(row: dict[str, Any], game: dict[str, Any], refs: set[str]) -> list[str]:
    issues: list[str] = []
    player = str(row.get("selected_player", ""))
    if player not in game.get("players", []):
        issues.append("selected_player_not_in_game")
    if has_cause(row):
        issues.append("forbidden_cause_field")
    evidence_refs = row.get("evidence_refs") or []
    if not evidence_refs:
        issues.append("missing_evidence_refs")
    for ref in evidence_refs:
        if ref not in refs:
            issues.append(f"unknown_evidence_ref:{ref}")
    if not any(player_related_ref(str(ref), player) for ref in evidence_refs):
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
            issues.extend(f"{block_name}.{field}:{issue}" for issue in repeated_phrase_issues(text))
    selected_text = flatten_text(row.get("selected_player_advice", {}))
    if player and player not in selected_text:
        issues.append("selected_player_advice_missing_player_id")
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
    return issues


def pack_label(row: dict[str, Any]) -> str:
    source = str(row.get("annotation_source_file", ""))
    match = re.search(r"annotation_pack_(\d{3})", source)
    if match:
        return f"annotation_pack_{match.group(1)}"
    task_id = str(row.get("task_id", ""))
    match = re.search(r"boot_v1_(\d{3})", task_id)
    return f"boot_v1_{match.group(1)}" if match else "unknown_pack"


def write_failure_reports(out: Path, rows: list[dict[str, Any]]) -> None:
    failed = [row for row in rows if not row.get("critic_passed")]
    failed_path = out.parent / "critic_failed_records.jsonl"
    summary_path = out.parent / "critic_summary.md"
    failed_path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in failed) + ("\n" if failed else ""),
        encoding="utf-8",
    )
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[pack_label(row)].append(row)
    lines = [
        "# WolfLens Bootstrap Critic Summary",
        "",
        f"- total: {len(rows)}",
        f"- passed: {sum(1 for row in rows if row.get('critic_passed'))}",
        f"- failed: {len(failed)}",
        "",
    ]
    for pack in sorted(grouped):
        lines.append(f"## {pack}")
        for row in grouped[pack]:
            status = "PASS" if row.get("critic_passed") else "FAIL"
            task = row.get("task_id") or row.get("analysis_id")
            reasons = row.get("reject_reasons") or []
            if reasons:
                lines.append(f"- {status} `{task}`: {', '.join(reasons)}")
            else:
                lines.append(f"- {status} `{task}`")
        lines.append("")
    if failed:
        lines.extend(
            [
                "## Need User Repair",
                "",
                "请把 FAIL 的 task 重新丢给 ChatGPT 网页修订，要求保持同一 task_id/game_id/selected_player/evidence_refs，并修复对应 reject_reasons。",
                "",
            ]
        )
    summary_path.write_text("\n".join(lines), encoding="utf-8")


def run(analysis_path: Path, games_dir: Path, out: Path) -> dict[str, Any]:
    rows = read_jsonl(analysis_path) if analysis_path.exists() else []
    games = {read_json(path)["game_id"]: read_json(path) for path in games_dir.glob("*.json")}
    refs_by_game = {game_id: evidence_index(game) for game_id, game in games.items()}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    output: list[dict[str, Any]] = []
    for row in rows:
        grouped[str(row.get("game_id", ""))].append(row)

    identical_players: set[tuple[str, str]] = set()
    for game_id, group in grouped.items():
        for i, left in enumerate(group):
            for right in group[i + 1 :]:
                if similarity(flatten_text(left.get("selected_player_advice", {})), flatten_text(right.get("selected_player_advice", {}))) >= 0.92:
                    identical_players.add((game_id, str(left.get("selected_player"))))
                    identical_players.add((game_id, str(right.get("selected_player"))))

    passed = 0
    for row in rows:
        game_id = str(row.get("game_id", ""))
        game = games.get(game_id)
        issues: list[str]
        if not game:
            issues = ["game_not_found"]
        else:
            issues = critic_one(row, game, refs_by_game[game_id])
        if (game_id, str(row.get("selected_player"))) in identical_players:
            issues.append("same_game_personal_advice_repeated")
        row = dict(row)
        quality = dict(row.get("quality") or {})
        if issues:
            quality["critic_passed"] = False
            quality["bootstrap_usable_for_sft"] = False
            row["warnings"] = []
        else:
            quality["critic_passed"] = True
            quality["bootstrap_usable_for_sft"] = True
            quality["teacher_reviewed"] = True
            row["teacher_reviewed"] = True
            row["teacher_source"] = row.get("teacher_source") or "chatgpt_web_or_manual_import"
            row["warnings"] = []
            passed += 1
        row["critic_passed"] = bool(quality.get("critic_passed"))
        row["bootstrap_usable_for_sft"] = bool(quality.get("bootstrap_usable_for_sft"))
        row["critic_issues"] = issues
        row["reject_reasons"] = issues
        row["quality"] = quality
        output.append(row)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in output) + ("\n" if output else ""), encoding="utf-8")
    if passed < len(output):
        write_failure_reports(out, output)
    return {"status": "ok", "rows": len(output), "critic_passed": passed, "out": str(out)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--analysis", default="data/analysis_bootstrap_v1/analysis_records.jsonl")
    parser.add_argument("--games-dir", default="data/games_bootstrap_v1")
    parser.add_argument("--out", default="data/analysis_bootstrap_v1/analysis_records.critic.jsonl")
    args = parser.parse_args()
    print(json.dumps(run(ROOT / args.analysis, ROOT / args.games_dir, ROOT / args.out), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
