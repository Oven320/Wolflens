from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")


def resolve_path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def has_cause(value: Any) -> bool:
    if isinstance(value, dict):
        return "cause" in value or any(has_cause(item) for item in value.values())
    if isinstance(value, list):
        return any(has_cause(item) for item in value)
    return False


def parse_json_text(text: str) -> dict[str, Any] | None:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.removeprefix("json").strip()
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start < 0 or end <= start:
            return None
        try:
            value = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
    return value if isinstance(value, dict) else None


def validate_output(value: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {"json_parse_ok": False, "blocks_ok": False, "no_cause": False}
    blocks_ok = all(isinstance(value.get(block), dict) for block in REQUIRED_BLOCKS)
    return {"json_parse_ok": True, "blocks_ok": blocks_ok, "no_cause": not has_cause(value)}


def load_model(base_model: str, adapter_path: Path | None = None):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer_source = str(adapter_path) if adapter_path is not None and adapter_path.exists() else base_model
    tokenizer = AutoTokenizer.from_pretrained(tokenizer_source)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        low_cpu_mem_usage=True,
        device_map="auto" if torch.cuda.is_available() else None,
    )
    if adapter_path is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter_path)
    model.eval()
    return tokenizer, model, torch


def generate_one(tokenizer, model, torch, sample: dict[str, Any], max_new_tokens: int) -> dict[str, Any]:
    messages = [dict(item) for item in sample["messages"][:2]]
    messages[0]["content"] = (
        messages[0]["content"]
        + "\n\n只输出一个严格 JSON 对象。顶层必须包含且只能包含："
        "schema_version, selected_player_advice, good_faction_advice, wolf_faction_advice, review_summary, quality_flags。"
        "四个建议块都必须包含 phenomenon, analysis, advice, evidence_refs。不要输出 markdown。"
    )
    if hasattr(tokenizer, "apply_chat_template"):
        prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        prompt = "\n".join(f"{item['role']}:\n{item['content']}" for item in messages) + "\nassistant:\n"
    encoded = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
    device = next(model.parameters()).device
    encoded = {key: value.to(device) for key, value in encoded.items()}
    with torch.inference_mode():
        output = model.generate(
            **encoded,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    text = tokenizer.decode(output[0][encoded["input_ids"].shape[1] :], skip_special_tokens=True)
    parsed = parse_json_text(text)
    return {"raw_text": text, "parsed": parsed, "checks": validate_output(parsed)}


def run_model(samples: list[dict[str, Any]], base_model: str, out: Path, adapter_path: Path | None, max_new_tokens: int) -> dict[str, Any]:
    out.parent.mkdir(parents=True, exist_ok=True)
    tokenizer, model, torch = load_model(base_model, adapter_path)
    rows: list[dict[str, Any]] = []
    for sample in samples:
        result = generate_one(tokenizer, model, torch, sample, max_new_tokens)
        rows.append(
            {
                "game_id": sample.get("meta", {}).get("game_id"),
                "selected_player": sample.get("meta", {}).get("selected_player"),
                **result,
            }
        )
    out.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
    passed = sum(1 for row in rows if all(row["checks"].values()))
    del model
    del tokenizer
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return {"out": str(out), "rows": len(rows), "passed": passed}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/sft_bootstrap_v1_smoke.json")
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--max-new-tokens", type=int, default=1024)
    args = parser.parse_args()
    config = read_json(ROOT / args.config)
    eval_file = resolve_path(str(config["eval_file"]))
    adapter_path = resolve_path(str(config["output_dir"]))
    status_path = resolve_path(str(config["run_dir"])) / "training_status.json"
    status = read_json(status_path) if status_path.exists() else {}
    base_model = str(status.get("base_model_used") or config["base_model"])
    samples = read_jsonl(eval_file)[: args.samples]
    run_dir = resolve_path(str(config["run_dir"]))
    base = run_model(samples, base_model, run_dir / "inference_base_samples.jsonl", None, args.max_new_tokens)
    adapter = {"out": str(run_dir / "inference_adapter_samples.jsonl"), "rows": 0, "passed": 0, "error": "adapter missing"}
    if (adapter_path / "adapter_config.json").exists():
        adapter = run_model(samples, base_model, run_dir / "inference_adapter_samples.jsonl", adapter_path, args.max_new_tokens)
    payload = {"status": "ok" if base["passed"] and adapter.get("passed") else "failed", "base_model": base_model, "base": base, "adapter": adapter}
    (run_dir / "inference_smoke_report.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if payload["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
