from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import random
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from train_wolflens_sft import validate_training_rows


SFT_FILE = ROOT / "data" / "sft" / "wolflens_sft_candidates_verified30.jsonl"
REPORT_PATH = ROOT / "runs" / "sft_verified30" / "eval_report.json"
FORBIDDEN_SHERIFF_TERMS = ("警徽流", "上警", "警下", "警长归票", "警徽归属")
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def validate_answer(answer: dict[str, Any], meta: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if "cause" in json.dumps(answer, ensure_ascii=False):
        issues.append("forbidden cause field")
    for name in REQUIRED_BLOCKS:
        block = answer.get(name)
        if not isinstance(block, dict):
            issues.append(f"missing block: {name}")
            continue
        for field in ("phenomenon", "analysis", "advice"):
            if not str(block.get(field, "")).strip():
                issues.append(f"empty field: {name}.{field}")
    text = json.dumps(answer, ensure_ascii=False)
    if not meta["has_sheriff"] and any(term in text for term in FORBIDDEN_SHERIFF_TERMS):
        issues.append("no-sheriff sample contains sheriff-only terms")
    if meta["win_condition"] == "kill_side" and not any(term in text for term in ("神职边", "平民边", "刀口")):
        issues.append("kill-side sample does not mention side exposure or kill value")
    return issues


def run_model(mode: str, row: dict[str, Any]) -> dict[str, Any]:
    from wolflens.llm_client import LLMClient

    previous = os.environ.get("WOLFLENS_MODEL_MODE")
    os.environ["WOLFLENS_MODEL_MODE"] = mode
    try:
        client = LLMClient()
        status = client.status()
        if not status["available"]:
            return {"status": "unavailable", "runtime": status, "output": None, "issues": []}
        messages = row["messages"]
        output = client.chat_sft_review_json(messages[0]["content"], messages[1]["content"], timeout=60)
        if output is None:
            return {"status": "no_valid_json", "runtime": status, "output": None, "issues": ["model did not return valid JSON"]}
        return {"status": "completed", "runtime": status, "output": output, "issues": validate_answer(output, row["meta"])}
    finally:
        if previous is None:
            os.environ.pop("WOLFLENS_MODEL_MODE", None)
        else:
            os.environ["WOLFLENS_MODEL_MODE"] = previous


def main() -> None:
    rows = validate_training_rows(SFT_FILE)
    samples = random.Random(20260602).sample(rows, 5)
    report: dict[str, Any] = {
        "generated_at": utc_now(),
        "dataset": str(SFT_FILE),
        "sample_count": len(samples),
        "note": "Base mode requires OPENAI_API_KEY. sft_verified30 mode runs locally only when the adapter exists. Unavailable modes retain prompts and expected checks for later manual execution.",
        "samples": [],
    }
    for row in samples:
        expected = json.loads(row["messages"][2]["content"])
        report["samples"].append(
            {
                "game_id": row["meta"]["game_id"],
                "selected_player": row["meta"]["selected_player"],
                "meta": row["meta"],
                "prompt": row["messages"][:2],
                "expected_answer_checks": {
                    "issues": validate_answer(expected, row["meta"]),
                    "required_blocks": list(REQUIRED_BLOCKS),
                    "required_fields": ["phenomenon", "analysis", "advice"],
                    "forbidden_fields": ["cause"],
                },
                "base": run_model("base", row),
                "sft_verified30": run_model("sft_verified30", row),
            }
        )
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {
        "report_path": str(REPORT_PATH),
        "samples": len(report["samples"]),
        "expected_check_failures": sum(bool(item["expected_answer_checks"]["issues"]) for item in report["samples"]),
        "base_statuses": sorted({item["base"]["status"] for item in report["samples"]}),
        "sft_statuses": sorted({item["sft_verified30"]["status"] for item in report["samples"]}),
        "sft_quality_passes": sum(
            item["sft_verified30"]["status"] == "completed" and not item["sft_verified30"]["issues"]
            for item in report["samples"]
        ),
        "sft_quality_failures": sum(bool(item["sft_verified30"]["issues"]) for item in report["samples"]),
    }
    report["summary"] = summary
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
