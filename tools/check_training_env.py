from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


def resolve_path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def load_config(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def package_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def torch_info() -> dict[str, Any]:
    info: dict[str, Any] = {"available": package_available("torch")}
    if not info["available"]:
        return info
    try:
        import torch

        info["version"] = torch.__version__
        info["cuda_available"] = bool(torch.cuda.is_available())
        info["cuda_device_count"] = int(torch.cuda.device_count()) if torch.cuda.is_available() else 0
        if torch.cuda.is_available():
            devices = []
            for index in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(index)
                devices.append(
                    {
                        "index": index,
                        "name": torch.cuda.get_device_name(index),
                        "total_memory_gb": round(props.total_memory / (1024**3), 2),
                    }
                )
            info["gpus"] = devices
        else:
            info["gpus"] = []
    except Exception as exc:
        info["error"] = str(exc)
    return info


def base_model_status(value: str) -> dict[str, Any]:
    if not value:
        return {"value": value, "status": "missing", "ready": False, "issue": "base_model is empty"}
    path = Path(value)
    if path.is_absolute() or any(sep in value for sep in ("\\", "/")) and not value.count("/") == 1:
        resolved = resolve_path(value)
        return {
            "value": value,
            "status": "local_path",
            "path": str(resolved),
            "exists": resolved.exists(),
            "ready": resolved.exists(),
            "issue": "" if resolved.exists() else "base_model local path does not exist",
        }
    return {
        "value": value,
        "status": "hub_model_id",
        "ready": True,
        "note": "Model id is not a local path. Training may download or use cache depending on the transformers environment.",
    }


def run(config_path: Path, out: Path) -> dict[str, Any]:
    config = load_config(config_path)
    train_file = resolve_path(str(config.get("train_file", "")))
    eval_file = resolve_path(str(config.get("eval_file", ""))) if config.get("eval_file") else None
    packages = {
        name: package_available(name)
        for name in ("transformers", "datasets", "peft", "trl", "accelerate", "bitsandbytes")
    }
    torch = torch_info()
    issues: list[str] = []
    if not train_file.exists():
        issues.append(f"train_file missing: {train_file}")
    if eval_file is not None and not eval_file.exists():
        issues.append(f"eval_file missing: {eval_file}")
    if not torch.get("available"):
        issues.append("torch is not available")
    if not torch.get("cuda_available"):
        issues.append("CUDA is not available")
    for name in ("transformers", "peft", "accelerate"):
        if not packages.get(name):
            issues.append(f"{name} is not available")
    if not packages.get("trl"):
        issues.append("trl is not available")
    needs_bnb = bool(config.get("use_4bit") or config.get("use_8bit"))
    if needs_bnb and not packages.get("bitsandbytes"):
        issues.append("bitsandbytes is not available")
    model = base_model_status(str(config.get("base_model", "")))
    if not model.get("ready"):
        issues.append(str(model.get("issue") or "base_model is not ready"))
    windows_bnb_note = ""
    if platform.system().lower() == "windows" and not packages.get("bitsandbytes"):
        windows_bnb_note = "Windows detected and bitsandbytes is unavailable. Prefer WSL2/Linux CUDA or a cloud GPU for QLoRA."
    payload = {
        "status": "ready" if not issues else "not_ready",
        "python_version": sys.version,
        "platform": platform.platform(),
        "config_path": str(config_path),
        "training_enabled": bool(config.get("training_enabled")),
        "train_file": {"path": str(train_file), "exists": train_file.exists()},
        "eval_file": {"path": str(eval_file) if eval_file else "", "exists": eval_file.exists() if eval_file else False},
        "base_model": model,
        "torch": torch,
        "packages": packages,
        "needs_bitsandbytes": needs_bnb,
        "output_dir": str(resolve_path(str(config.get("output_dir", "")))),
        "run_dir": str(resolve_path(str(config.get("run_dir", "")))),
        "issues": issues,
        "windows_bitsandbytes_note": windows_bnb_note,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/sft_bootstrap_v1.json")
    parser.add_argument("--out", default="runs/wolflens_bootstrap_v1_sft/training_env_report.json")
    args = parser.parse_args()
    print(json.dumps(run(ROOT / args.config, ROOT / args.out), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
