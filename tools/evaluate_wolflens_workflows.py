from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUNS = ROOT / "runs" / "workflow_compare_v1"
CASES_DIR = ROOT / "data" / "eval_cases_human_style_v1"

BANNED = [
    "这局不是单纯旁观位",
    "D1首置位表达位",
    "做得好的地方是",
    "风险是",
    "稳妥选择是",
    "他至少说过",
    "公开记录是",
    "和 P1 直接相关",
    "少一点噪音，判断会更稳",
    "你先说站边的第一理由",
    "看票型",
    "不要被带节奏",
    "制造混乱",
]

ROLE_MARKERS = {
    "预言家对跳位": ["预言家", "对跳", "查杀", "金水"],
    "警长位": ["警长", "警徽"],
    "夜死信息位": ["夜死", "死亡", "倒牌"],
    "警徽流遗留信息位": ["警徽流", "警徽", "遗留"],
    "警徽流遗留位": ["警徽流", "警徽", "遗留"],
    "被抗推位": ["抗推", "放逐", "票压"],
    "倒钩嫌疑位": ["倒钩", "补票", "做身份"],
    "长线顺票位": ["补票", "跟票", "顺"],
}


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def _load_focus(case_id: str) -> dict[str, Any]:
    path = CASES_DIR / case_id / "expected_player_focus.json"
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def _load_facts(case_id: str) -> dict[str, Any]:
    path = CASES_DIR / case_id / "expected_key_facts.json"
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def _text(row: dict[str, Any]) -> str:
    return " ".join(
        [
            str(row.get("title", "")),
            str(row.get("natural_text", "")),
            str(row.get("detail_steps", "")),
            str(row.get("copyable_script", "")),
        ]
    )


def _schema_valid(row: dict[str, Any]) -> bool:
    if row.get("status") != "ok":
        return False
    if not row.get("selected_player"):
        return False
    if not isinstance(row.get("detail_steps"), list):
        return False
    return bool(row.get("natural_text"))


def _contains_any(text: str, needles: list[str]) -> bool:
    return any(needle in text for needle in needles)


def _has_template(text: str) -> bool:
    return any(phrase in text for phrase in BANNED)


def _identity_score(text: str, focus_types: list[str]) -> float:
    if not focus_types:
        return 0.5
    hits = 0
    total = 0
    for focus in focus_types:
        markers = ROLE_MARKERS.get(focus)
        if not markers:
            continue
        total += 1
        if _contains_any(text, markers):
            hits += 1
    return hits / total if total else 0.5


def _grounding_score(text: str, expected: dict[str, Any]) -> float:
    actions = [str(item) for item in expected.get("core_actions", [])]
    if not actions:
        return 0.5
    hits = 0
    for action in actions:
        players = set(re.findall(r"P\d+", action))
        keywords = [token for token in ("警徽", "夜死", "死亡", "放逐", "投", "查杀", "金水", "遗言", "猎人", "开枪") if token in action]
        if any(player in text for player in players) and (not keywords or any(key in text for key in keywords)):
            hits += 1
    return hits / len(actions)


def _score_row(row: dict[str, Any]) -> dict[str, Any]:
    case_id = str(row.get("case_id", ""))
    player = str(row.get("selected_player", ""))
    focus = _load_focus(case_id).get(player, {})
    facts = _load_facts(case_id)
    text = _text(row)
    schema_valid = _schema_valid(row)
    selected_player_ok = player in text if schema_valid else False
    template_free = not _has_template(text)
    night_dead = any(item.get("player") == player for item in facts.get("deaths", []))
    night_dead_no_next_round = not (night_dead and ("下一轮" in text or "下轮" in text or "怎么说" in text))
    sheriff_vote_ok = True
    if case_id == "case_9p_standard" and player == "P7":
        sheriff_vote_ok = "压力票" not in text and "P3/P5 投 P7" not in text
    death_exile_ok = True
    if night_dead and "放逐" in text and "夜" not in text and "死亡" not in text:
        death_exile_ok = False
    role_score = _identity_score(text, [str(item) for item in focus.get("focus_type", [])])
    grounding = _grounding_score(text, focus)
    human_tone = 1.0 if template_free and any(token in text for token in ("这张牌", "这票", "生前", "警徽", "收益", "风险", "回头")) else 0.4 if template_free else 0.0
    p7_special = None
    if case_id == "case_9p_standard" and player == "P7":
        required = ["P3", "P8", "P6", "P2", "警徽流", "夜死"]
        p7_special = {
            "required_terms": required,
            "missing_terms": [term for term in required if term not in text],
            "no_next_round": night_dead_no_next_round,
            "sheriff_vote_not_pressure": sheriff_vote_ok,
        }
    scores = {
        "schema": 1.0 if schema_valid else 0.0,
        "selected_player": 1.0 if selected_player_ok else 0.0,
        "sheriff_vote": 1.0 if sheriff_vote_ok else 0.0,
        "death_exile": 1.0 if death_exile_ok else 0.0,
        "identity_action": role_score,
        "grounding": grounding,
        "human_tone": human_tone,
        "template_free": 1.0 if template_free else 0.0,
        "night_dead_no_next_round": 1.0 if night_dead_no_next_round else 0.0,
    }
    return {
        "workflow": row.get("workflow", ""),
        "status": row.get("status", ""),
        "case_id": case_id,
        "selected_player": player,
        "scores": scores,
        "overall": round(sum(scores.values()) / len(scores), 3),
        "p7_special": p7_special,
        "text_excerpt": text[:300],
    }


def _aggregate(scored: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in scored:
        grouped[str(row["workflow"])].append(row)
    report = {}
    for workflow, rows in grouped.items():
        active = [row for row in rows if row["status"] == "ok"]
        denom = active or rows
        metrics: dict[str, float] = {}
        for key in ("schema", "selected_player", "sheriff_vote", "death_exile", "identity_action", "grounding", "human_tone", "template_free", "night_dead_no_next_round"):
            metrics[key] = round(sum(row["scores"][key] for row in denom) / len(denom), 3) if denom else 0.0
        report[workflow] = {
            "rows": len(rows),
            "active_rows": len(active),
            "average_overall": round(sum(row["overall"] for row in denom) / len(denom), 3) if denom else 0.0,
            "metrics": metrics,
            "statuses": sorted(set(str(row["status"]) for row in rows)),
        }
    return report


def _write_compare_md(path: Path, aggregate: dict[str, Any]) -> None:
    lines = ["# WolfLens workflow_compare_v1 评测对比", ""]
    lines.append("| Workflow | Active / Rows | Overall | Schema | Grounding | Player Specific | Human Tone | Status |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
    for workflow, data in aggregate.items():
        metrics = data["metrics"]
        lines.append(
            f"| {workflow} | {data['active_rows']} / {data['rows']} | {data['average_overall']} | {metrics['schema']} | {metrics['grounding']} | {metrics['selected_player']} | {metrics['human_tone']} | {', '.join(data['statuses'])} |"
        )
    lines.append("")
    lines.append("结论：当前只有 `profile_rule_v1` 实际生成产品可用结果；prompt/critic 分支已生成 prompt，等待外部强模型；bootstrap_v2 adapter 不建议作为默认。")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_judge_sheet(path: Path, scored: list[dict[str, Any]]) -> None:
    lines = ["# Human Judge Sheet", ""]
    for row in scored:
        lines.append(f"## {row['workflow']} / {row['case_id']} / {row['selected_player']}")
        lines.append(f"- Status: {row['status']}")
        lines.append(f"- Overall: {row['overall']}")
        lines.append("- [ ] 个人建议是否个性化")
        lines.append("- [ ] 是否引用玩家自己的发言/投票/被投/死亡/警徽流")
        lines.append("- [ ] 是否误读警长票/放逐票")
        lines.append("- [ ] 夜死玩家是否没有写下一轮发言")
        lines.append("- [ ] 是否像真实狼人杀复盘")
        lines.append("- [ ] 是否适合进入后续 reference_analysis")
        lines.append("")
        lines.append("> 摘要：" + row["text_excerpt"].replace("\n", " "))
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_p7_audit(path: Path, scored: list[dict[str, Any]]) -> None:
    rows = [row for row in scored if row["case_id"] == "case_9p_standard" and row["selected_player"] == "P7"]
    lines = ["# P7 Focus Audit", ""]
    lines.append("正确口径：P7 是警长 + 预言家对跳位 + 第一夜死亡位 + 警徽流遗留信息位。建议应提到 P3、P8、P6、P2、警徽流、夜死；不得写“下一轮 P7 怎么说”；不得把 P3/P5 投 P7 写成压力票。")
    for row in rows:
        special = row.get("p7_special") or {}
        lines.append("")
        lines.append(f"## {row['workflow']} ({row['status']})")
        lines.append(f"- Overall: {row['overall']}")
        lines.append(f"- Missing terms: {', '.join(special.get('missing_terms') or []) or 'none'}")
        lines.append(f"- No next round: {special.get('no_next_round')}")
        lines.append(f"- Sheriff vote not pressure: {special.get('sheriff_vote_not_pressure')}")
        lines.append("")
        lines.append("> " + row["text_excerpt"].replace("\n", " "))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", default=str(DEFAULT_RUNS))
    args = parser.parse_args()
    runs = Path(args.runs)
    rows = []
    for name in ("profile_rule_v1.jsonl", "sft_adapter_v2.jsonl", "prompt_workflows.jsonl"):
        rows.extend(_read_jsonl(runs / name))
    scored = [_score_row(row) for row in rows]
    aggregate = _aggregate(scored)
    report = {"status": "ok", "rows": len(rows), "aggregate": aggregate, "items": scored}
    (runs / "eval_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_compare_md(runs / "eval_compare_report.md", aggregate)
    _write_judge_sheet(runs / "human_judge_sheet.md", scored)
    _write_p7_audit(runs / "p7_focus_audit.md", scored)
    print(json.dumps({"status": "ok", "rows": len(rows), "workflows": list(aggregate)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
