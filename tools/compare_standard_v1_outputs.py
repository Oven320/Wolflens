"""Compare base/profile/bootstrap/standard_v1 smoke outputs conservatively."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RUN_DIR = ROOT / "runs" / "wolflens_standard_v1_sft"
SFT_PATH = ROOT / "data" / "sft" / "exports" / "wolflens_sft_standard_v1.jsonl"
PROFILE_REPORT = ROOT / "runs" / "workflow_compare_v1" / "eval_report.json"
BOOTSTRAP_V2_ADAPTER = ROOT / "models" / "wolflens_bootstrap_v2_lora" / "adapter_config.json"
STANDARD_ADAPTER = ROOT / "models" / "wolflens_standard_v1_lora" / "adapter_config.json"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def has_template(text: str) -> bool:
    banned = [
        "这局不是单纯旁观位",
        "做得好的地方是",
        "风险是",
        "稳妥选择是",
        "投票理由没接上会被当成顺票",
    ]
    return any(item in text for item in banned)


def target_quality() -> dict[str, Any]:
    rows = read_jsonl(SFT_PATH) if SFT_PATH.exists() else []
    parsed = []
    for row in rows:
        assistant = json.loads(row["messages"][2]["content"])
        parsed.append((row, assistant))
    p7 = [
        assistant
        for row, assistant in parsed
        if row["meta"]["game_id"] == "rs_seed_9p_standard" and row["meta"]["selected_player"] == "P7"
    ]
    text = "\n".join(json.dumps(assistant, ensure_ascii=False) for _, assistant in parsed)
    return {
        "rows": len(rows),
        "schema_ok": len(rows) == 27 and all("selected_player_advice" in assistant for _, assistant in parsed),
        "template_phrase_found": has_template(text),
        "p7_ok": bool(p7) and "下一轮" not in json.dumps(p7[0], ensure_ascii=False) and "警徽给 P3" in json.dumps(p7[0], ensure_ascii=False),
        "faction_blocks_present": all("good_faction_advice" in assistant and "wolf_faction_advice" in assistant for _, assistant in parsed),
    }


def main() -> None:
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    training_status_path = RUN_DIR / "training_status.json"
    train_status = read_json(training_status_path) if training_status_path.exists() else {}
    inference_path = RUN_DIR / "inference_smoke_report.json"
    inference = read_json(inference_path) if inference_path.exists() else {}

    base = {
        "status": "skipped_no_direct_base_generation" if not inference else inference.get("base", {}).get("status", "see_inference_report"),
        "note": "Base generation is only available when run_bootstrap_inference_smoke completes.",
        "inference_report": str(inference_path) if inference else "",
    }
    profile = {
        "status": "ok" if PROFILE_REPORT.exists() else "missing",
        "source": str(PROFILE_REPORT),
        "note": "profile_rule_v1 remains product default.",
    }
    if PROFILE_REPORT.exists():
        profile["summary"] = read_json(PROFILE_REPORT).get("summary") or read_json(PROFILE_REPORT)
    bootstrap = {
        "status": "adapter_exists_not_promoted" if BOOTSTRAP_V2_ADAPTER.exists() else "adapter_missing",
        "adapter_path": str(BOOTSTRAP_V2_ADAPTER.parent),
        "note": "Earlier workflow comparison did not promote bootstrap_v2 as default due unstable free JSON generation.",
    }
    standard = {
        "status": "trained" if STANDARD_ADAPTER.exists() and train_status.get("status") in {"trained", "fallback_trained"} else train_status.get("status", "adapter_missing"),
        "adapter_path": str(STANDARD_ADAPTER.parent),
        "base_model_used": train_status.get("base_model_used"),
        "final_train_loss": train_status.get("final_train_loss"),
        "final_eval_loss": train_status.get("final_eval_loss"),
        "target_quality": target_quality(),
        "inference": inference,
    }

    reports = {
        "eval_report_base.json": base,
        "eval_report_profile_rule.json": profile,
        "eval_report_bootstrap_v2.json": bootstrap,
        "eval_report_standard_v1.json": standard,
    }
    for name, payload in reports.items():
        (RUN_DIR / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# standard_v1 eval compare",
        "",
        f"- base: {base['status']}",
        f"- profile_rule_v1: {profile['status']} (default remains profile_rule_v1)",
        f"- bootstrap_v2: {bootstrap['status']}",
        f"- standard_v1: {standard['status']}",
        f"- standard_v1 base_model_used: {standard.get('base_model_used')}",
        f"- standard_v1 final_train_loss: {standard.get('final_train_loss')}",
        f"- standard_v1 final_eval_loss: {standard.get('final_eval_loss')}",
        f"- standard_v1 inference: {(standard.get('inference') or {}).get('status', 'missing')}",
        f"- standard_v1 target schema_ok: {standard['target_quality']['schema_ok']}",
        f"- standard_v1 target p7_ok: {standard['target_quality']['p7_ok']}",
        "",
        "Conclusion: standard_v1 can be tested as an optional adapter only if training and inference smoke both pass. It should not replace profile_rule_v1 on this dataset size.",
    ]
    (RUN_DIR / "eval_compare_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "run_dir": str(RUN_DIR), "standard_v1": standard["status"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
