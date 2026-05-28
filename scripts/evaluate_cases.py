from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import UserPerspective


def load_manifest(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def top_risk_players(result, limit: int = 3) -> list[str]:
    rows = result.compact_report.player_risk_cards if result.compact_report else []
    players = []
    for row in rows[:limit]:
        players.append(row.get("玩家") or row.get("Player"))
    return [p for p in players if p]


def evaluate_case(case: dict, cases_dir: Path) -> dict:
    text = (cases_dir / case["file"]).read_text(encoding="utf-8")
    perspective = None
    if case.get("user_perspective"):
        perspective = UserPerspective(**case["user_perspective"])
    result = WolfLensPipeline().run(
        text,
        input_format="text",
        language="zh",
        focus_player=case.get("focus_player"),
        user_perspective=perspective,
    )

    missing_codes = {item.code for item in result.missing_info.items}
    timeline = "\n".join(result.compact_report.key_takeaways if result.compact_report else [])
    top_players = top_risk_players(result)
    scenario = result.counterfactuals[0].scenario if result.counterfactuals else ""
    compact_text = "\n".join(result.compact_report.key_takeaways if result.compact_report else [])
    route = result.routing_decision
    strategy_text = "\n".join(item.action + "\n" + (item.speech_template or "") for item in result.candidate_strategies)
    evidence_labels = "\n".join(card.short_label for card in result.evidence_store.values())
    risk_text = "\n".join(str(row) for row in (result.compact_report.player_risk_cards if result.compact_report else []))
    conflict = result.conflict_frame
    state_text = "\n".join(item.model_dump_json() for item in result.player_public_states)
    questions = [item.suggested_question for item in result.player_public_states if item.suggested_question]
    advice_text = "\n".join(item.model_dump_json() for item in result.player_advices.values())

    should_contain = case.get("counterfactual_should_contain")
    should_not_contain = case.get("counterfactual_should_not_contain")
    checks = {
        "players": set(case.get("expected_players", [])).issubset(set(result.config.players)),
        "missing_info": set(case.get("expected_missing_info", [])).issubset(missing_codes),
        "key_conflict": all(token in timeline for token in case.get("expected_key_conflict_contains", [])),
        "risk_players": bool(set(top_players) & set(case.get("reasonable_risk_players", []))) if case.get("reasonable_risk_players") else True,
        "counterfactual_contains": (should_contain in scenario) if should_contain else True,
        "counterfactual_not_forbidden": (should_not_contain not in scenario) if should_not_contain else True,
        "compactness": len(compact_text) <= 450,
        "no_raw_ids": not any(raw in compact_text for raw in ["B-E", "S-E"]),
    }
    if case.get("expected_situation_type"):
        checks["situation_type"] = route is not None and route.situation_type == case["expected_situation_type"]
    if case.get("expected_selected_analyzers"):
        selected = set(route.selected_analyzers if route else [])
        checks["selected_analyzers"] = set(case["expected_selected_analyzers"]).issubset(selected)
    if case.get("expected_tom_flags"):
        checks["tom_flags"] = bool(route and route.requires_tom)
    if case.get("expected_missing_info_flags"):
        checks["missing_info_flags"] = set(case["expected_missing_info_flags"]).issubset(set(route.missing_info_flags if route else []))
    if case.get("expected_strategy_keywords"):
        checks["strategy_keywords"] = all(keyword in strategy_text for keyword in case["expected_strategy_keywords"])
    if case.get("expected_risk_labels"):
        checks["risk_labels"] = all(label in risk_text for label in case["expected_risk_labels"])
    if case.get("expected_evidence_labels"):
        checks["evidence_labels"] = all(label in evidence_labels for label in case["expected_evidence_labels"])
    if case.get("expected_conflict_type"):
        checks["conflict_frame"] = conflict is not None and conflict.conflict_type == case["expected_conflict_type"]
    if case.get("expected_side_a_players"):
        checks["side_a_players"] = conflict is not None and set(case["expected_side_a_players"]).issubset(set(conflict.side_a_players))
    if case.get("expected_side_b_players"):
        checks["side_b_players"] = conflict is not None and set(case["expected_side_b_players"]).issubset(set(conflict.side_b_players))
    if case.get("expected_neutral_players"):
        checks["neutral_players"] = conflict is not None and set(case["expected_neutral_players"]).issubset(set(conflict.neutral_players))
    if case.get("expected_review_priority"):
        checks["review_priority"] = conflict is not None and bool(set(case["expected_review_priority"]) & set(conflict.review_priority_players))
    if case.get("expected_state_keywords"):
        checks["player_public_state"] = all(keyword in state_text for keyword in case["expected_state_keywords"])
    if case.get("require_specific_questions"):
        checks["specific_questions"] = bool(questions) and len(set(questions)) >= max(1, len(questions) // 2)
    if case.get("expected_advice_keywords"):
        checks["advice_keywords"] = all(keyword in advice_text for keyword in case["expected_advice_keywords"])
    if case.get("require_best_and_avoid"):
        checks["best_and_avoid"] = "best_next_sentence" in advice_text and "avoid_sentence" in advice_text
    if case.get("require_user_advice"):
        checks["user_advice"] = "我自己" in result.player_advices
    if case.get("avoid_conviction_language"):
        positive_advice_text = "\n".join(
            item.current_position + "\n" + item.best_next_sentence + "\n" + "\n".join(strategy.action for strategy in item.strategies)
            for item in result.player_advices.values()
        )
        checks["avoid_conviction"] = all(token not in (compact_text + positive_advice_text) for token in ["一定是狼", "必定是狼"])
    if case.get("avoid_reliability_contradiction"):
        checks["reliability_consistency"] = "可靠性：高" not in compact_text or ("缺口" not in compact_text and "缺失" not in compact_text)
    score = sum(1 for ok in checks.values() if ok)
    return {
        "id": case["id"],
        "score": score,
        "total": len(checks),
        "checks": checks,
        "top_risk_players": top_players,
        "missing_codes": sorted(missing_codes),
        "counterfactual": scenario,
        "situation_type": route.situation_type if route else "",
        "selected_analyzers": route.selected_analyzers if route else [],
        "conflict_frame": conflict.model_dump() if conflict else {},
        "questions": questions,
        "compact_chars": len(compact_text),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default=str(ROOT / "examples" / "eval_cases" / "manifest.yaml"))
    parser.add_argument("--out", default=str(ROOT / "results" / "eval_v0_4_beta.json"))
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    cases_dir = manifest_path.parent
    manifest = load_manifest(manifest_path)
    results = [evaluate_case(case, cases_dir) for case in manifest["cases"]]
    total_score = sum(item["score"] for item in results)
    total = sum(item["total"] for item in results)
    summary = {
        "suite": "wolflens_eval_cases_v0_4_beta",
        "num_cases": len(results),
        "score": total_score,
        "total": total,
        "accuracy": round(total_score / total, 3) if total else 0,
        "results": results,
        "notes": [
            "This is a small local smoke-evaluation suite, not a substitute for Werewolf Among Us, Mafiascum, or AIWolf benchmarks.",
            "It checks parser coverage, missing-info detection, compactness, raw-id hiding, situation routing, ToM flags, conflict frames, player states, advice specificity, and counterfactual direction.",
        ],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
