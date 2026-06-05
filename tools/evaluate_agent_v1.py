from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from wolflens.advisor_agent_v1 import generate_review_advice_agent_v1
from wolflens.schema import GameConfig


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def case_dirs(cases: Path) -> list[Path]:
    return [path for path in sorted(cases.iterdir()) if path.is_dir() and (path / "input.txt").exists()]


def has_bad_template(value: Any) -> bool:
    text = _visible_text(value)
    return any(
        phrase in text
        for phrase in (
            "这局不是单纯旁观位",
            "做得好的地方是",
            "风险是",
            "稳妥选择是",
            "不要被带节奏",
            "看票型",
        )
    )


def score_output(game_id: str, player: str, output: dict[str, Any]) -> dict[str, Any]:
    text = _visible_text(output)
    personal_text = _block_text(output.get("selected_player_advice"))
    schema = all(isinstance(output.get(block), dict) for block in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"))
    p7_ok = True
    if game_id == "case_9p_standard" and player == "P7":
        p7_ok = all(item in text for item in ("警长", "P3", "P8", "第一夜")) and not _has_dead_player_forward_advice(personal_text, player) and "压力票" not in text
    evidence_dump = _looks_like_evidence_dump(output.get("selected_player_advice"))
    return {
        "schema_pass": schema,
        "selected_player_specificity": player in text,
        "no_template_phrases": not has_bad_template(output),
        "death_legacy_correctness": not _has_dead_player_forward_advice(personal_text, player) if "夜死" in personal_text or "倒牌" in personal_text or "出局" in personal_text else True,
        "p7_special_case_correctness": p7_ok,
        "human_tone": not has_bad_template(output),
        "not_evidence_dump": not evidence_dump,
        "human_review_like": not evidence_dump and not has_bad_template(output),
        "status": output.get("status", "ok"),
    }


def _block_text(block: Any) -> str:
    if not isinstance(block, dict):
        return ""
    return " ".join(str(block.get(key) or "") for key in ("player_id", "title", "phenomenon", "analysis", "advice"))


def _visible_text(value: Any) -> str:
    if not isinstance(value, dict):
        return str(value)
    parts: list[str] = []
    for block_name in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"):
        parts.append(_block_text(value.get(block_name)))
    parts.extend(str(flag) for flag in value.get("quality_flags", []) if isinstance(flag, str))
    return " ".join(parts)


def _has_dead_player_forward_advice(text: str, player: str) -> bool:
    allowed_negations = ("不是看他下一轮", "不是讨论他下一轮", "不写下一轮")
    if any(item in text for item in allowed_negations):
        stripped = text
        for item in allowed_negations:
            stripped = stripped.replace(item, "")
        return f"{player} 下一轮" in stripped or f"下一轮 {player}" in stripped
    return f"{player} 下一轮" in text or f"下一轮 {player}" in text


def _looks_like_evidence_dump(block: Any) -> bool:
    if not isinstance(block, dict):
        return True
    phenomenon = str(block.get("phenomenon") or "")
    refs = block.get("evidence_refs") or []
    if "可见信息里最该回看的点是" in phenomenon:
        return True
    if phenomenon.count("；") >= 2 and len(phenomenon) > 180:
        return True
    if isinstance(refs, list) and refs and any(len(str(ref)) > 160 and str(ref) in phenomenon for ref in refs):
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/eval_cases_human_style_v1")
    parser.add_argument("--out", default="runs/agent_v1_eval")
    args = parser.parse_args()
    cases = ROOT / args.cases
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    p7_detail = []
    for case in case_dirs(cases):
        facts = read_json(case / "expected_key_facts.json")
        focus = read_json(case / "expected_player_focus.json")
        text = (case / "input.txt").read_text(encoding="utf-8")
        config = GameConfig(
            players=facts["players"],
            roles={},
            win_condition=facts.get("win_condition", "kill_side"),
            has_sheriff=bool(facts.get("has_sheriff")),
        )
        for player in focus:
            local = generate_review_advice_agent_v1(text, player, config, mode="local_profile")
            style = generate_review_advice_agent_v1(text, player, config, mode="style_rewriter_adapter")
            prompt = generate_review_advice_agent_v1(text, player, config, mode="llm_prompt_only")
            for workflow, output in (
                ("agent_v1_local_profile", local),
                ("agent_v1_style_rewriter_adapter", style),
                ("agent_v1_llm_prompt_only", prompt),
            ):
                metrics = score_output(case.name, player, output)
                rows.append({"workflow": workflow, "case_id": case.name, "selected_player": player, **metrics})
            if case.name == "case_9p_standard" and player == "P7":
                p7_detail.append({"local_profile": local, "style_rewriter_adapter": style, "llm_prompt_only": prompt})

    summary = defaultdict(lambda: Counter())
    for row in rows:
        workflow = row["workflow"]
        summary[workflow]["rows"] += 1
        for key in (
            "schema_pass",
            "selected_player_specificity",
            "no_template_phrases",
            "death_legacy_correctness",
            "p7_special_case_correctness",
            "human_tone",
            "not_evidence_dump",
            "human_review_like",
        ):
            if row.get(key):
                summary[workflow][key] += 1
    report = {
        "status": "ok",
        "rows": rows,
        "summary": {workflow: dict(counts) for workflow, counts in summary.items()},
        "comparisons": {
            "profile_rule_v1": "see runs/workflow_compare_v1/eval_report.json",
            "standard_v1_adapter_raw": "see runs/wolflens_standard_v1_sft/failure_analysis.json",
            "agent_v1_local_profile": "evaluated_here",
            "agent_v1_style_rewriter_adapter": "fallback_to_local_profile_when_adapter_unstable",
            "llm_prompt_only": "prompts_generated_no_provider_call",
        },
    }
    (out / "eval_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# agent_v1 eval compare", ""]
    for workflow, counts in report["summary"].items():
        total = counts["rows"]
        lines.append(f"## {workflow}")
        for key, value in counts.items():
            if key != "rows":
                lines.append(f"- {key}: {value}/{total}")
        lines.append("")
    (out / "eval_compare_report.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "p7_case_detail.md").write_text("# P7 case detail\n\n```json\n" + json.dumps(p7_detail, ensure_ascii=False, indent=2) + "\n```\n", encoding="utf-8")
    judge_lines = ["# agent_v1 human judge sheet", ""]
    judge_v2 = ["# agent_v1 human judge sheet v2", ""]
    review_pack = ["# agent_v1 manual review pack v2", ""]
    for row in rows:
        if row["workflow"] == "agent_v1_local_profile":
            judge_lines.append(f"- [ ] {row['case_id']} {row['selected_player']}: schema={row['schema_pass']} template_free={row['no_template_phrases']}")
            natural_score = 5 if row["human_review_like"] else 3
            personal_score = 5 if row["selected_player_specificity"] else 2
            judge_v2.extend(
                [
                    f"## {row['case_id']} {row['selected_player']}",
                    "",
                    f"- Schema：{'pass' if row['schema_pass'] else 'fail'}",
                    f"- 事实对齐：{'pass' if row['p7_special_case_correctness'] and row['death_legacy_correctness'] else 'fail'}",
                    f"- 玩家定位：{'pass' if row['selected_player_specificity'] else 'fail'}",
                    f"- 语言自然度：{natural_score}",
                    f"- 个性化程度：{personal_score}",
                    f"- 是否证据堆叠：{'no' if row['not_evidence_dump'] else 'yes'}",
                    f"- 是否像人类复盘：{'yes' if row['human_review_like'] else 'no'}",
                    "- 主要问题：",
                    f"- 推荐进入 SFT：{'yes' if row['schema_pass'] and row['human_review_like'] and row['selected_player_specificity'] else 'no'}",
                    "",
                ]
            )
    (out / "human_judge_sheet.md").write_text("\n".join(judge_lines) + "\n", encoding="utf-8")
    (out / "human_judge_sheet_v2.md").write_text("\n".join(judge_v2) + "\n", encoding="utf-8")

    for case in case_dirs(cases):
        facts = read_json(case / "expected_key_facts.json")
        focus = read_json(case / "expected_player_focus.json")
        text = (case / "input.txt").read_text(encoding="utf-8")
        config = GameConfig(
            players=facts["players"],
            roles={},
            win_condition=facts.get("win_condition", "kill_side"),
            has_sheriff=bool(facts.get("has_sheriff")),
        )
        review_pack.extend([f"## {case.name}", ""])
        for player in focus:
            output = generate_review_advice_agent_v1(text, player, config, mode="local_profile")
            personal = output.get("selected_player_advice") or {}
            review_pack.extend(
                [
                    f"### {player}",
                    "",
                    f"**现象**：{personal.get('phenomenon', '')}",
                    "",
                    f"**分析**：{personal.get('analysis', '')}",
                    "",
                    f"**建议**：{personal.get('advice', '')}",
                    "",
                ]
            )
    (out / "manual_review_pack_v2.md").write_text("\n".join(review_pack) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "rows": len(rows), "out": str(out)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
