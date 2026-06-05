from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from wolflens.advisor_agent_v1 import generate_review_advice_agent_v1
from wolflens.parser import GameParser
from wolflens.player_registry import get_authoritative_players
from wolflens.schema import GameConfig


CASES = {
    "case_6p": ROOT / "data" / "eval_cases_human_style_v1" / "case_6p_standard",
    "case_9p": ROOT / "data" / "eval_cases_human_style_v1" / "case_9p_standard",
    "case_12p": ROOT / "data" / "eval_cases_human_style_v1" / "case_12p_standard",
}
OUT_DIR = ROOT / "runs" / "agent_v1_ui_smoke"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def visible_text(output: dict[str, Any]) -> str:
    parts = []
    for block in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"):
        value = output.get(block) or {}
        parts.append(" ".join(str(value.get(key, "")) for key in ("title", "phenomenon", "analysis", "advice")))
    return "\n".join(parts)


def schema_ok(output: dict[str, Any]) -> bool:
    for block in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"):
        value = output.get(block)
        if not isinstance(value, dict):
            return False
        for field in ("title", "phenomenon", "analysis", "advice", "evidence_refs"):
            if field not in value or value[field] in ("", [], None):
                return False
    return True


def report_case(case_id: str, case_dir: Path) -> dict[str, Any]:
    facts = read_json(case_dir / "expected_key_facts.json")
    focus = read_json(case_dir / "expected_player_focus.json")
    text = (case_dir / "input.txt").read_text(encoding="utf-8")
    parser = GameParser()
    parsed = parser.parse_result(text, input_format="text")
    config = GameConfig(
        players=facts["players"],
        roles={},
        win_condition=facts.get("win_condition", "kill_side"),
        has_sheriff=bool(facts.get("has_sheriff")),
    )
    players_info = get_authoritative_players(config=config, events=parsed.events)
    selected_players = [player for player in focus if player in players_info["players"]]
    rows = []
    md = [f"# agent_v1 UI smoke: {case_id}", ""]
    for player in selected_players:
        output = generate_review_advice_agent_v1(text, player, config, mode="local_profile")
        body = visible_text(output)
        p7_human = True
        if facts.get("case_id") == "case_9p_standard" and player == "P7":
            p7_human = all(token in body for token in ("第一天拿到警徽", "第一夜倒牌", "P8")) and "可见信息里最该回看的点是" not in body
        dead_next = ("已经倒牌" in body or "出局" in body or "第一夜" in body) and (f"{player} 下一轮" in body or f"下一轮 {player}" in body)
        row = {
            "selected_player": player,
            "schema_ok": schema_ok(output),
            "p7_human_review": p7_human,
            "dead_player_no_next_round": not dead_next,
            "not_evidence_dump": "可见信息里最该回看的点是" not in body,
            "good_wolf_different": output.get("good_faction_advice", {}).get("advice") != output.get("wolf_faction_advice", {}).get("advice"),
            "status": output.get("status", "ok"),
        }
        rows.append(row)
        personal = output.get("selected_player_advice") or {}
        md.extend(
            [
                f"## {player}",
                "",
                f"- schema_ok: `{row['schema_ok']}`",
                f"- not_evidence_dump: `{row['not_evidence_dump']}`",
                "",
                f"**现象**：{personal.get('phenomenon', '')}",
                "",
                f"**分析**：{personal.get('analysis', '')}",
                "",
                f"**建议**：{personal.get('advice', '')}",
                "",
            ]
        )
    phases = sorted({event.round_id for event in parsed.events})
    summary = {
        "case_id": case_id,
        "input": str(case_dir / "input.txt"),
        "events": len(parsed.events),
        "phase_keys": phases,
        "player_count": len(players_info["players"]),
        "players": players_info["players"],
        "selected_players_valid": len(selected_players) == len(focus),
        "rows": rows,
        "passed": all(row["schema_ok"] and row["not_evidence_dump"] and row["dead_player_no_next_round"] and row["good_wolf_different"] and row["status"] == "ok" for row in rows),
    }
    (OUT_DIR / f"{case_id}_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summaries = [report_case(case_id, path) for case_id, path in CASES.items()]
    report = {"status": "ok" if all(item["passed"] for item in summaries) else "failed", "cases": summaries}
    (OUT_DIR / "ui_smoke_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
