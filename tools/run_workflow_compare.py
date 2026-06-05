from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from wolflens.pipeline import WolfLensPipeline

DEFAULT_CASES = ROOT / "data" / "eval_cases_human_style_v1"
EXP_DIR = ROOT / "experiments" / "workflow_compare_v1"
RUN_DIR = ROOT / "runs" / "workflow_compare_v1"
PROMPT_DIR = RUN_DIR / "prompts"
ADAPTER_DIR = ROOT / "models" / "wolflens_bootstrap_v2_lora"


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _safe_text(value: Any) -> str:
    return str(value or "").strip()


def _load_cases(cases_dir: Path) -> list[dict[str, Any]]:
    cases = []
    for case_dir in sorted(cases_dir.glob("case_*")):
        input_path = case_dir / "input.txt"
        facts_path = case_dir / "expected_key_facts.json"
        focus_path = case_dir / "expected_player_focus.json"
        if input_path.exists() and facts_path.exists() and focus_path.exists():
            cases.append(
                {
                    "case_id": case_dir.name,
                    "case_dir": case_dir,
                    "input_text": input_path.read_text(encoding="utf-8-sig"),
                    "facts": _read_json(facts_path),
                    "focus": _read_json(focus_path),
                }
            )
    return cases


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _profile_rule_v1(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pipeline = WolfLensPipeline()
    rows: list[dict[str, Any]] = []
    for case in cases:
        try:
            result = pipeline.run(case["input_text"], input_format="text")
            styled = result.styled_outputs or {}
            players = styled.get("players", {})
        except Exception as exc:  # pragma: no cover - recorded for diagnostics
            for player in case["focus"]:
                rows.append(
                    {
                        "workflow": "profile_rule_v1",
                        "status": "failed",
                        "case_id": case["case_id"],
                        "selected_player": player,
                        "error": repr(exc),
                    }
                )
            continue
        for player, expected in case["focus"].items():
            block = players.get(player, {})
            rows.append(
                {
                    "workflow": "profile_rule_v1",
                    "status": "ok" if block else "missing_player_output",
                    "case_id": case["case_id"],
                    "selected_player": player,
                    "title": block.get("title", "下一轮怎么说") if isinstance(block, dict) else "",
                    "natural_text": _safe_text(block.get("natural_text") if isinstance(block, dict) else ""),
                    "detail_steps": block.get("detail_steps", []) if isinstance(block, dict) else [],
                    "copyable_script": _safe_text(block.get("copyable_script") if isinstance(block, dict) else ""),
                    "expected_focus_type": expected.get("focus_type", []),
                    "expected_core_actions": expected.get("core_actions", []),
                }
            )
    return rows


def _adapter_v2(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    adapter_exists = (ADAPTER_DIR / "adapter_config.json").exists()
    status = "skipped_no_adapter" if not adapter_exists else "skipped_no_cached_base_model_or_reliable_free_generation"
    rows = []
    for case in cases:
        for player, expected in case["focus"].items():
            rows.append(
                {
                    "workflow": "sft_adapter_v2",
                    "status": status,
                    "case_id": case["case_id"],
                    "selected_player": player,
                    "natural_text": "",
                    "detail_steps": [],
                    "copyable_script": "",
                    "expected_focus_type": expected.get("focus_type", []),
                    "expected_core_actions": expected.get("core_actions", []),
                    "note": "bootstrap_v2 adapter exists but previous smoke showed strict JSON free generation unstable; this comparison does not promote it as product default.",
                }
            )
    return rows


def _structured_prompt(case: dict[str, Any], player: str) -> str:
    return f"""你是 WolfLens 狼人杀复盘助手。请只基于公开对局文本，生成 selected_player 的复盘建议。

要求：
- 输出严格 JSON。
- 字段包含 phenomenon / analysis / advice / evidence_refs。
- 不要使用 cause 字段。
- 不要把警长票当放逐压力。
- 夜死玩家不要写“下一轮怎么说”。
- 必须引用具体发言、投票、死亡、警徽流或遗言。

【case_id】{case['case_id']}
【selected_player】{player}
【board_config】{case['facts'].get('board_config')}
【win_condition】{case['facts'].get('win_condition')}
【has_sheriff】{case['facts'].get('has_sheriff')}

【对局文本】
{case['input_text']}
"""


def _critic_prompt(generator_output_placeholder: str, case: dict[str, Any], player: str) -> str:
    return f"""请作为 WolfLens critic 审查下面的复盘建议草稿。

重点检查：
1. 是否围绕 {player}。
2. 是否误读警长票/放逐票。
3. 是否对夜死玩家写了“下一轮”。
4. 是否引用具体发言、投票、死亡、警徽流。
5. 是否出现模板句。

【参考关键事实】
{json.dumps(case['facts'], ensure_ascii=False, indent=2)}

【草稿】
{generator_output_placeholder}
"""


def _refiner_prompt(case: dict[str, Any], player: str) -> str:
    return f"""请根据 generator 草稿和 critic 意见，重写 {player} 的 WolfLens 复盘建议。
要求保持 JSON schema，不新增现实人格推断，不偷看隐藏身份，只用公开信息。
"""


def _write_prompts(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    PROMPT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    provider = os.getenv("WOLFLENS_LLM_PROVIDER") or os.getenv("OPENAI_API_KEY")
    for case in cases:
        players = ["P7"] if case["case_id"] == "case_9p_standard" else [next(iter(case["focus"]))]
        for player in players:
            structured = _structured_prompt(case, player)
            stem = f"{case['case_id']}_{player}"
            if case["case_id"] == "case_9p_standard" and player == "P7":
                structured_path = PROMPT_DIR / "case_9p_P7_structured_prompt.txt"
                generator_path = PROMPT_DIR / "case_9p_P7_generator.txt"
                critic_path = PROMPT_DIR / "case_9p_P7_critic.txt"
                refiner_path = PROMPT_DIR / "case_9p_P7_refiner.txt"
            else:
                structured_path = PROMPT_DIR / f"{stem}_structured_prompt.txt"
                generator_path = PROMPT_DIR / f"{stem}_generator.txt"
                critic_path = PROMPT_DIR / f"{stem}_critic.txt"
                refiner_path = PROMPT_DIR / f"{stem}_refiner.txt"
            structured_path.write_text(structured, encoding="utf-8")
            generator_path.write_text(structured, encoding="utf-8")
            critic_path.write_text(_critic_prompt("<generator output here>", case, player), encoding="utf-8")
            refiner_path.write_text(_refiner_prompt(case, player), encoding="utf-8")
            rows.append(
                {
                    "workflow": "structured_prompt_v1",
                    "status": "skipped_no_provider" if not provider else "prompt_ready_provider_not_called",
                    "case_id": case["case_id"],
                    "selected_player": player,
                    "prompt_path": str(structured_path),
                    "natural_text": "",
                    "detail_steps": [],
                    "copyable_script": "",
                }
            )
            rows.append(
                {
                    "workflow": "critic_refine_prompt_v1",
                    "status": "skipped_no_provider" if not provider else "prompt_ready_provider_not_called",
                    "case_id": case["case_id"],
                    "selected_player": player,
                    "generator_prompt_path": str(generator_path),
                    "critic_prompt_path": str(critic_path),
                    "refiner_prompt_path": str(refiner_path),
                    "natural_text": "",
                    "detail_steps": [],
                    "copyable_script": "",
                }
            )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default=str(DEFAULT_CASES))
    args = parser.parse_args()

    cases = _load_cases(Path(args.cases))
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    (EXP_DIR / "README.md").write_text(
        "# workflow_compare_v1\n\n比较 profile_rule_v1、bootstrap_v2 adapter、structured prompt 和 critic/refine prompt。当前不自动调用外部强模型。\n",
        encoding="utf-8",
    )
    profile_rows = _profile_rule_v1(cases)
    adapter_rows = _adapter_v2(cases)
    prompt_rows = _write_prompts(cases)
    _write_jsonl(RUN_DIR / "profile_rule_v1.jsonl", profile_rows)
    _write_jsonl(RUN_DIR / "sft_adapter_v2.jsonl", adapter_rows)
    _write_jsonl(RUN_DIR / "prompt_workflows.jsonl", prompt_rows)
    summary = {
        "status": "ok",
        "cases": [case["case_id"] for case in cases],
        "profile_rule_v1_rows": len(profile_rows),
        "sft_adapter_v2_rows": len(adapter_rows),
        "prompt_rows": len(prompt_rows),
        "run_dir": str(RUN_DIR),
    }
    (RUN_DIR / "workflow_run_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
