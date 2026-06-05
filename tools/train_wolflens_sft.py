from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import importlib.util
import json
import gc
from pathlib import Path
import random
import traceback
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "configs" / "sft_verified30.json"
REQUIRED_ASSISTANT_BLOCKS = (
    "selected_player_advice",
    "good_faction_advice",
    "wolf_faction_advice",
    "review_summary",
)
REQUIRED_META = (
    "win_condition",
    "has_sheriff",
    "truth_completeness",
    "verification_ready",
    "dataset_use",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def resolve_path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def load_config(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def has_cause_key(value: Any) -> bool:
    if isinstance(value, dict):
        return "cause" in value or any(has_cause_key(item) for item in value.values())
    if isinstance(value, list):
        return any(has_cause_key(item) for item in value)
    return False


def validate_training_rows(path: Path, *, min_ready: int = 20) -> list[dict[str, Any]]:
    problems: list[str] = []
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            problems.append(f"line {line_number}: invalid JSON: {exc}")
            continue
        rows.append(row)
        if set(row) != {"messages", "meta"}:
            problems.append(f"line {line_number}: must contain only messages and meta")
            continue
        messages = row.get("messages")
        if not isinstance(messages, list) or [item.get("role") for item in messages] != ["system", "user", "assistant"]:
            problems.append(f"line {line_number}: messages roles must be system/user/assistant")
            continue
        try:
            assistant = json.loads(messages[2]["content"])
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            problems.append(f"line {line_number}: assistant.content is not stringified JSON: {exc}")
            continue
        for block_name in REQUIRED_ASSISTANT_BLOCKS:
            block = assistant.get(block_name)
            if not isinstance(block, dict):
                problems.append(f"line {line_number}: missing assistant block {block_name}")
                continue
            for field in ("phenomenon", "analysis", "advice", "evidence_refs"):
                if not block.get(field):
                    problems.append(f"line {line_number}: {block_name}.{field} is empty")
        if has_cause_key(assistant):
            problems.append(f"line {line_number}: forbidden cause field")
        meta = row.get("meta") or {}
        for field in REQUIRED_META:
            if field not in meta:
                problems.append(f"line {line_number}: missing meta.{field}")
    ready_count = sum(bool(row.get("meta", {}).get("verification_ready")) for row in rows)
    if ready_count < min_ready:
        problems.append(f"verification_ready=true count must be >= {min_ready}, got {ready_count}")
    if problems:
        raise ValueError("training data validation failed:\n" + "\n".join(problems))
    return rows


def dependency_status() -> dict[str, bool]:
    return {
        package: importlib.util.find_spec(package) is not None
        for package in ("torch", "transformers", "datasets", "peft", "accelerate", "bitsandbytes")
    }


def write_status(run_dir: Path, payload: dict[str, Any], file_name: str) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / file_name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def format_chat(tokenizer: Any, messages: list[dict[str, str]]) -> str:
    if hasattr(tokenizer, "apply_chat_template"):
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
    return "\n".join(f"{message['role']}:\n{message['content']}" for message in messages)


def format_prompt(tokenizer: Any, messages: list[dict[str, str]]) -> str:
    prompt_messages = messages[:2]
    if hasattr(tokenizer, "apply_chat_template"):
        return tokenizer.apply_chat_template(prompt_messages, tokenize=False, add_generation_prompt=True)
    return "\n".join(f"{message['role']}:\n{message['content']}" for message in prompt_messages) + "\nassistant:\n"


def get_lora_config(config: dict[str, Any]) -> dict[str, Any]:
    nested = config.get("lora") or {}
    return {
        "r": int(config.get("lora_r", nested.get("r", 8))),
        "alpha": int(config.get("lora_alpha", nested.get("alpha", 16))),
        "dropout": float(config.get("lora_dropout", nested.get("dropout", 0.05))),
        "target_modules": list(config.get("target_modules", nested.get("target_modules", ["q_proj", "k_proj", "v_proj", "o_proj"]))),
    }


def is_oom_error(exc: BaseException) -> bool:
    text = f"{type(exc).__name__}: {exc}".lower()
    return "out of memory" in text or "cuda oom" in text or "页面文件太小" in text or "os error 1455" in text or "cublas" in text and "alloc" in text


def clear_cuda_cache() -> None:
    gc.collect()
    try:
        import torch

        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()
    except Exception:
        pass


def model_attempts(config: dict[str, Any]) -> list[tuple[str, int]]:
    models = [str(config["base_model"])] + [str(item) for item in config.get("fallback_base_models", [])]
    first_seq = int(config.get("max_seq_length", config.get("max_length", 2048)))
    seqs = [first_seq]
    fallback_values = config.get("max_seq_length_fallbacks") or [1536, 1024, 768, 512]
    for value in fallback_values:
        value = int(value)
        if value < first_seq and value not in seqs:
            seqs.append(value)
    attempts: list[tuple[str, int]] = []
    for model in models:
        for seq_len in seqs:
            attempts.append((model, seq_len))
    return attempts


def train_once(
    config: dict[str, Any],
    rows: list[dict[str, Any]],
    eval_rows: list[dict[str, Any]],
    status: dict[str, Any],
    *,
    base_model: str,
    seq_len: int,
) -> dict[str, Any]:
    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        DataCollatorForSeq2Seq,
        Trainer,
        TrainingArguments,
        set_seed,
    )

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for this bootstrap v1 LoRA smoke trial")
    if (config.get("use_4bit") or config.get("use_8bit")) and importlib.util.find_spec("bitsandbytes") is None:
        status.setdefault("warnings", []).append("bitsandbytes unavailable; disabling 4bit/8bit for this run")
        config["use_4bit"] = False
        config["use_8bit"] = False
    seed = int(config["seed"])
    random.seed(seed)
    set_seed(seed)
    output_dir = resolve_path(str(config["output_dir"]))
    output_dir.mkdir(parents=True, exist_ok=True)
    if config.get("clear_cuda_cache_before_load", True):
        clear_cuda_cache()
    from_pretrained_kwargs = {"trust_remote_code": False}
    if config.get("local_files_only"):
        from_pretrained_kwargs["local_files_only"] = True
    tokenizer = AutoTokenizer.from_pretrained(base_model, **from_pretrained_kwargs)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    dtype_name = str(config.get("torch_dtype") or ("float16" if config.get("fp16", True) else "float32"))
    dtype = torch.float16 if dtype_name in {"float16", "fp16", "torch.float16"} else torch.float32
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        dtype=dtype,
        low_cpu_mem_usage=bool(config.get("low_cpu_mem_usage", True)),
        **from_pretrained_kwargs,
    )
    model.config.use_cache = False
    if config.get("gradient_checkpointing", True):
        model.gradient_checkpointing_enable()
    lora = get_lora_config(config)
    model = get_peft_model(
        model,
        LoraConfig(
            r=int(lora["r"]),
            lora_alpha=int(lora["alpha"]),
            lora_dropout=float(lora["dropout"]),
            target_modules=list(lora["target_modules"]),
            task_type="CAUSAL_LM",
        ),
    )

    def tokenize(row: dict[str, Any]) -> dict[str, Any]:
        messages = row["messages"]
        prompt = format_prompt(tokenizer, messages)
        target = messages[2]["content"] + (tokenizer.eos_token or "")
        prompt_ids = tokenizer(prompt, add_special_tokens=False)["input_ids"]
        target_ids = tokenizer(target, add_special_tokens=False)["input_ids"]
        input_ids = (prompt_ids + target_ids)[:seq_len]
        labels = ([-100] * len(prompt_ids) + target_ids)[:seq_len]
        attention_mask = [1] * len(input_ids)
        if all(label == -100 for label in labels):
            labels[-1] = input_ids[-1]
        encoded = {"input_ids": input_ids, "attention_mask": attention_mask, "labels": labels}
        return encoded

    dataset = Dataset.from_list(rows).map(tokenize, remove_columns=["messages", "meta"])
    eval_dataset = Dataset.from_list(eval_rows).map(tokenize, remove_columns=["messages", "meta"]) if eval_rows else None
    eval_strategy = str(config.get("eval_strategy", config.get("evaluation_strategy", "no"))) if eval_dataset is not None else "no"
    args = TrainingArguments(
        output_dir=str(resolve_path(str(config["run_dir"])) / "checkpoints"),
        num_train_epochs=float(config["num_train_epochs"]),
        learning_rate=float(config["learning_rate"]),
        per_device_train_batch_size=int(config["per_device_train_batch_size"]),
        per_device_eval_batch_size=int(config.get("per_device_eval_batch_size", config["per_device_train_batch_size"])),
        gradient_accumulation_steps=int(config["gradient_accumulation_steps"]),
        logging_steps=int(config["logging_steps"]),
        save_strategy=str(config["save_strategy"]),
        eval_strategy=eval_strategy,
        warmup_ratio=float(config.get("warmup_ratio", 0.0)),
        fp16=bool(config["fp16"]),
        bf16=bool(config.get("bf16", False)),
        gradient_checkpointing=bool(config["gradient_checkpointing"]),
        report_to=[],
        remove_unused_columns=False,
        optim=str(config.get("optim", "adamw_torch")),
        dataloader_num_workers=int(config.get("dataloader_num_workers", 0)),
        seed=seed,
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=dataset,
        eval_dataset=eval_dataset,
        data_collator=DataCollatorForSeq2Seq(tokenizer=tokenizer, padding=True, label_pad_token_id=-100),
    )
    result = trainer.train()
    eval_metrics = trainer.evaluate() if eval_dataset is not None else {}
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    return {"train_metrics": result.metrics, "eval_metrics": eval_metrics, "adapter_path": str(output_dir)}


def train(config: dict[str, Any], rows: list[dict[str, Any]], eval_rows: list[dict[str, Any]], status: dict[str, Any]) -> None:
    attempts_log: list[dict[str, Any]] = []
    for index, (base_model, seq_len) in enumerate(model_attempts(config), start=1):
        attempt = {"attempt": index, "base_model": base_model, "max_seq_length": seq_len, "status": "started"}
        attempts_log.append(attempt)
        status["attempts"] = attempts_log
        write_status(resolve_path(str(config["run_dir"])), status, "training_status.json")
        try:
            clear_cuda_cache()
            result = train_once(config, rows, eval_rows, status, base_model=base_model, seq_len=seq_len)
            train_metrics = result.get("train_metrics") or {}
            eval_metrics = result.get("eval_metrics") or {}
            attempt["status"] = "trained"
            status.update(
                {
                    "status": "trained" if index == 1 else "fallback_trained",
                    "completed_at": utc_now(),
                    "base_model_used": base_model,
                    "adapter_path": result["adapter_path"],
                    "max_seq_length_used": seq_len,
                    "final_train_loss": train_metrics.get("train_loss"),
                    "final_eval_loss": eval_metrics.get("eval_loss"),
                    "train_metrics": train_metrics,
                    "eval_metrics": eval_metrics,
                    "error": None,
                }
            )
            status.pop("traceback", None)
            write_status(resolve_path(str(config["run_dir"])), status, "training_status.json")
            return
        except Exception as exc:
            attempt["status"] = "failed"
            attempt["error"] = str(exc)
            attempt["is_oom"] = is_oom_error(exc)
            if "1455" in str(exc) or "页面文件太小" in str(exc):
                attempt["failure_stage"] = "model_load_or_tensor_mapping"
                status.setdefault("recommendations", []).append("Windows page file is too small. Increase virtual memory or use WSL2/Linux/cloud GPU.")
            status["error"] = str(exc)
            status["traceback"] = traceback.format_exc()
            write_status(resolve_path(str(config["run_dir"])), status, "training_status.json")
            clear_cuda_cache()
            continue
    status["status"] = "failed"
    status["completed_at"] = utc_now()
    status.setdefault("base_model_used", None)
    status.setdefault("adapter_path", str(resolve_path(str(config["output_dir"]))))
    status.setdefault("final_train_loss", None)
    status.setdefault("final_eval_loss", None)
    write_status(resolve_path(str(config["run_dir"])), status, "training_status.json")
    raise RuntimeError("All LoRA smoke training attempts failed. See training_status.json")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and optionally LoRA-train WolfLens verified30")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--train", action="store_true", help="run LoRA training after validation")
    parser.add_argument("--force-train", action="store_true", help="override training_enabled=false in config")
    args = parser.parse_args()

    config_path = Path(args.config)
    config = load_config(config_path)
    train_file = resolve_path(str(config["train_file"]))
    eval_file = resolve_path(str(config["eval_file"])) if config.get("eval_file") else None
    run_dir = resolve_path(str(config["run_dir"]))
    status: dict[str, Any] = {
        "run_name": config["run_name"],
        "started_at": utc_now(),
        "requested_action": "train" if args.train else "validate_only",
        "config_path": str(config_path),
        "train_file": str(train_file),
        "eval_file": str(eval_file) if eval_file else "",
        "base_model": config["base_model"],
        "adapter_path": str(resolve_path(str(config["output_dir"]))),
        "base_model_used": None,
        "train_samples": None,
        "eval_samples": None,
        "epochs": config.get("num_train_epochs"),
        "final_train_loss": None,
        "final_eval_loss": None,
        "error": None,
        "dependencies": dependency_status(),
    }
    status_file = "train_status.json" if args.train else "validation_status.json"
    try:
        rows = validate_training_rows(train_file)
        eval_rows = validate_training_rows(eval_file, min_ready=1) if eval_file and eval_file.exists() else []
        status["validated_rows"] = len(rows)
        status["validated_eval_rows"] = len(eval_rows)
        status["train_samples"] = len(rows)
        status["eval_samples"] = len(eval_rows)
        status["verification_ready_rows"] = sum(bool(row["meta"]["verification_ready"]) for row in rows)
        if not args.train:
            status["status"] = "validated_not_trained"
            status["base_model_used"] = None
            status["reason"] = (
                "Validation only. SFT training is paused by default while GameRecord/AnalysisRecord "
                "boundaries are being reviewed."
            )
        elif not bool(config.get("training_enabled", False)) and not args.force_train:
            status["status"] = "training_disabled"
            status["base_model_used"] = None
            status["reason"] = (
                "SFT training is paused by default while WolfLens data architecture is being cleaned up. "
                "Set training_enabled=true and pass --force-train only after manual approval."
            )
        else:
            train(config, rows, eval_rows, status)
    except Exception as exc:
        status["status"] = "blocked"
        status["reason"] = str(exc)
        status["traceback"] = traceback.format_exc()
        write_status(run_dir, status, status_file)
        raise
    write_status(run_dir, status, status_file)
    print(json.dumps(status, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
