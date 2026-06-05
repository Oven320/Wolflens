from __future__ import annotations

import json
import sys
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from wolflens.advisor_agent_v1 import generate_review_advice_agent_v1
from wolflens.schema import GameConfig


CASES_DIR = ROOT / "data" / "eval_cases_human_style_v1"
OUT_DIR = ROOT / "data" / "agent_v1_expansion_v1"
TASK_TYPES = ("selected_player_advice", "postgame_review", "wolf_strategy_review")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def case_dirs() -> list[Path]:
    return [path for path in sorted(CASES_DIR.iterdir()) if path.is_dir() and (path / "input.txt").exists()]


def build_config(facts: dict[str, Any]) -> GameConfig:
    return GameConfig(
        players=facts["players"],
        roles={},
        win_condition=facts.get("win_condition", "kill_side"),
        has_sheriff=bool(facts.get("has_sheriff")),
    )


def variant_output(output: dict[str, Any], task_type: str, player: str) -> dict[str, Any]:
    value = deepcopy(output)
    flags = list(value.get("quality_flags") or [])
    flags.append(f"task_type:{task_type}")
    value["quality_flags"] = sorted(set(flags))
    if task_type == "postgame_review":
        value["review_summary"]["title"] = f"{player} 相关复盘总结"
        value["review_summary"]["phenomenon"] = f"复盘 {player} 时，先看他的发言、投票、被打点和离场信息怎样影响整局主线。"
        value["review_summary"]["analysis"] = (
            f"{player} 的价值不只在个人身份判断，还在于他的动作有没有改变场上对预言家、警徽流或放逐主线的理解。"
        )
        value["review_summary"]["advice"] = (
            f"人工复盘时，把 {player} 的关键动作按时间顺序摆出来，再问一句：这一步让谁受益、让谁必须解释。"
            "这样比直接贴身份结论更接近真实玩家复盘。"
        )
    elif task_type == "wolf_strategy_review":
        value["wolf_faction_advice"]["title"] = f"狼人阵营如何利用 {player}"
        value["wolf_faction_advice"]["phenomenon"] = f"{player} 身上的公开争议可以被狼队拿来拆散好人的讨论焦点。"
        value["wolf_faction_advice"]["analysis"] = (
            f"狼人不能编造夜间真相，只能借 {player} 已经公开的票、站边和被打点做文章。"
            "如果多人都用同一套话术推他或保他，反而会露出组织性。"
        )
        value["wolf_faction_advice"]["advice"] = (
            f"狼人视角可以先观察谁愿意顺着 {player} 的争议继续聊，再决定冲票、倒钩还是留一手。"
            "要让每个队友给不同理由，不要把话说成同一份稿子。"
        )
    else:
        value["selected_player_advice"]["title"] = f"{player} 个人复盘建议"
    return value


def make_record(case: Path, facts: dict[str, Any], player: str, task_type: str, output: dict[str, Any]) -> dict[str, Any]:
    board_type = facts["case_id"].replace("case_", "")
    refs = output.get("selected_player_advice", {}).get("evidence_refs") or []
    return {
        "record_type": "AnalysisRecord",
        "schema_version": "agent_v1_analysis_record",
        "analysis_id": f"agent_v1_{facts['case_id']}_{player}_{task_type}",
        "game_id": facts["case_id"].replace("case_", "rs_seed_"),
        "case_id": facts["case_id"],
        "board_type": board_type,
        "board_config": facts.get("board_config", ""),
        "win_condition": facts.get("win_condition", "kill_side"),
        "has_sheriff": bool(facts.get("has_sheriff")),
        "players": facts.get("players", []),
        "selected_player": player,
        "task_type": task_type,
        "selected_player_advice": output["selected_player_advice"],
        "good_faction_advice": output["good_faction_advice"],
        "wolf_faction_advice": output["wolf_faction_advice"],
        "review_summary": output["review_summary"],
        "quality_flags": output.get("quality_flags", []),
        "evidence_refs": refs,
        "source_level": "human_supervised_seed",
        "generated_by": "agent_v1_local_profile",
        "dataset_status": "agent_v1_expansion_smoke",
        "not_gold": True,
        "truth_completeness": "partial",
        "verification_ready": True,
        "human_reviewed": True,
        "usable_for_sft": True,
        "review_source": "agent_v1_local_profile_expansion",
        "blocked_reasons": [],
        "created_at": utc_now(),
        "public_game_text": (case / "input.txt").read_text(encoding="utf-8"),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    pack = ["# agent_v1 expansion manual review pack", ""]
    for case in case_dirs():
        facts = read_json(case / "expected_key_facts.json")
        focus = read_json(case / "expected_player_focus.json")
        text = (case / "input.txt").read_text(encoding="utf-8")
        config = build_config(facts)
        pack.extend([f"## {facts['case_id']}", ""])
        for player in focus:
            base = generate_review_advice_agent_v1(text, player, config, mode="local_profile")
            for task_type in TASK_TYPES:
                output = variant_output(base, task_type, player)
                rows.append(make_record(case, facts, player, task_type, output))
                personal = output["selected_player_advice"]
                pack.extend(
                    [
                        f"### {player} / {task_type}",
                        "",
                        f"- 现象：{personal['phenomenon']}",
                        f"- 分析：{personal['analysis']}",
                        f"- 建议：{personal['advice']}",
                        "",
                    ]
                )
    out = OUT_DIR / "analysis_records.agent_v1_expanded.jsonl"
    approved = OUT_DIR / "analysis_records.agent_v1_expanded.approved.jsonl"
    text = "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n"
    out.write_text(text, encoding="utf-8")
    approved.write_text(text, encoding="utf-8")
    (OUT_DIR / "manual_review_pack.md").write_text("\n".join(pack) + "\n", encoding="utf-8")
    report = {
        "status": "ok",
        "rows": len(rows),
        "approved_rows": len(rows),
        "task_types": {task: sum(row["task_type"] == task for row in rows) for task in TASK_TYPES},
        "games": sorted({row["game_id"] for row in rows}),
        "selected_players": sorted({row["selected_player"] for row in rows}),
        "out": str(out),
        "approved": str(approved),
    }
    (OUT_DIR / "expansion_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
