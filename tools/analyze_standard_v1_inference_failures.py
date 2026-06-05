from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RUN_DIR = ROOT / "runs" / "wolflens_standard_v1_sft"
EVAL_PATH = ROOT / "data" / "sft" / "exports" / "wolflens_sft_standard_v1_eval.jsonl"
OUT_JSON = RUN_DIR / "failure_analysis.json"
OUT_MD = RUN_DIR / "failure_analysis.md"
REQUIRED = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def classify(row: dict[str, Any]) -> list[str]:
    labels = []
    parsed = row.get("parsed")
    raw = str(row.get("raw_text") or "")
    player = row.get("selected_player")
    if not isinstance(parsed, dict):
        labels.append("json_unparseable")
    else:
        missing = [name for name in REQUIRED if not isinstance(parsed.get(name), dict)]
        if missing:
            labels.append("missing_fields")
        text = json.dumps(parsed, ensure_ascii=False)
        if player and player not in text:
            labels.append("selected_player_inconsistent")
        if "cause" in text:
            labels.append("cause_field")
    if _is_repetitive(raw):
        labels.append("repetitive_output")
    if any(phrase in raw for phrase in ("做得好的地方是", "风险是", "稳妥选择是", "这局不是单纯旁观位")):
        labels.append("template_phrase")
    if row.get("game_id") == "rs_seed_9p_standard" and player == "P7":
        if "下一轮" in raw:
            labels.append("night_dead_next_round")
        if "压力票" in raw or "P3/P5 给 P7 压力" in raw:
            labels.append("sheriff_vote_as_pressure")
        if "警徽给 P3" not in raw and "P3" not in raw:
            labels.append("p7_legacy_missing")
    if parsed and isinstance(parsed, dict):
        good = json.dumps(parsed.get("good_faction_advice", {}), ensure_ascii=False)
        wolf = json.dumps(parsed.get("wolf_faction_advice", {}), ensure_ascii=False)
        if good and wolf and good == wolf:
            labels.append("faction_advice_too_similar")
    if re.search(r"(真实身份|守卫守|女巫救|实际狼刀)", raw):
        labels.append("hidden_truth_leak")
    return labels or ["passed"]


def _is_repetitive(text: str) -> bool:
    sentences = [item.strip() for item in re.split(r"[。！？\n]", text) if len(item.strip()) > 8]
    counts = Counter(sentences)
    return any(count >= 3 for count in counts.values())


def main() -> None:
    adapter_rows = read_jsonl(RUN_DIR / "inference_adapter_samples.jsonl")
    base_rows = read_jsonl(RUN_DIR / "inference_base_samples.jsonl")
    eval_rows = read_jsonl(EVAL_PATH)
    rows = []
    counts = Counter()
    for source, source_rows in (("adapter", adapter_rows), ("base", base_rows)):
        for row in source_rows:
            labels = classify(row)
            counts.update((source, label) for label in labels)
            rows.append({"source": source, "game_id": row.get("game_id"), "selected_player": row.get("selected_player"), "labels": labels})
    report = {
        "status": "ok",
        "eval_rows": len(eval_rows),
        "adapter_rows": len(adapter_rows),
        "base_rows": len(base_rows),
        "counts": {f"{source}:{label}": count for (source, label), count in counts.items()},
        "rows": rows,
        "conclusion": {
            "adapter_for_reasoning": "not_recommended",
            "adapter_for_style_rewriter": "possible_only_with_short_structured_input_and_schema_repair",
            "needs_constrained_decoding_or_repair": True,
            "notes": [
                "standard_v1 adapter smoke did not reliably produce WolfLens schema.",
                "P7 case repeated text and failed JSON parsing.",
                "Use profile_rule/agent_v1 for facts; adapter may only be tested as a short style rewriter with fallback.",
            ],
        },
    }
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# standard_v1 inference failure analysis",
        "",
        f"- eval rows: {len(eval_rows)}",
        f"- base rows: {len(base_rows)}",
        f"- adapter rows: {len(adapter_rows)}",
        "",
        "## Counts",
    ]
    for key, count in sorted(report["counts"].items()):
        lines.append(f"- {key}: {count}")
    lines.extend([
        "",
        "## Conclusion",
        "- Adapter is not recommended for reasoning.",
        "- It may only be tested as a short structured style rewriter.",
        "- Constrained decoding / schema repair is required before any UI use.",
    ])
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
