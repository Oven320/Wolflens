from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def is_approvable(row: dict[str, Any]) -> bool:
    quality = row.get("quality") or {}
    return (
        row.get("critic_passed") is True
        and quality.get("critic_passed") is True
        and quality.get("evidence_grounded") is True
        and not row.get("critic_issues")
        and not row.get("reject_reasons")
    )


def run(input_path: Path, out: Path, approve_all_critic_passed: bool) -> dict[str, Any]:
    if not approve_all_critic_passed:
        raise ValueError("Approval requires --approve-all-critic-passed after human batch review.")
    rows = read_jsonl(input_path) if input_path.exists() else []
    approved: list[dict[str, Any]] = []
    blocked: list[str] = []
    for row in rows:
        row_id = str(row.get("analysis_id") or row.get("task_id"))
        if not is_approvable(row):
            blocked.append(row_id)
            continue
        row = dict(row)
        quality = dict(row.get("quality") or {})
        quality["human_reviewed"] = True
        quality["bootstrap_usable_for_sft"] = True
        quality.setdefault("manual_labeled", True)
        quality.setdefault("chatgpt_web_labeled", True)
        row["human_reviewed"] = True
        row["bootstrap_usable_for_sft"] = True
        row["manual_labeled"] = bool(quality.get("manual_labeled"))
        row["chatgpt_web_labeled"] = bool(quality.get("chatgpt_web_labeled"))
        row["quality"] = quality
        approved.append(row)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in approved) + ("\n" if approved else ""), encoding="utf-8")
    return {"status": "ok", "approved": len(approved), "blocked": len(blocked), "blocked_ids": blocked[:50], "out": str(out)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/analysis_bootstrap_v1/analysis_records.critic.jsonl")
    parser.add_argument("--out", default="data/analysis_bootstrap_v1/analysis_records.approved.jsonl")
    parser.add_argument("--approve-all-critic-passed", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            run(ROOT / args.input, ROOT / args.out, approve_all_critic_passed=args.approve_all_critic_passed),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
