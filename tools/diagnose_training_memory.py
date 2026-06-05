from __future__ import annotations

import argparse
import importlib
import json
import platform
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs" / "sft_agent_v1_smoke.json"
OUT_DIR = ROOT / "runs" / "wolflens_agent_v1_sft"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def package_version(name: str) -> str | None:
    try:
        mod = importlib.import_module(name)
    except Exception:
        return None
    return str(getattr(mod, "__version__", "installed"))


def run_ps(command: str) -> dict[str, Any]:
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=20,
        )
        return {"returncode": result.returncode, "stdout": result.stdout.strip(), "stderr": result.stderr.strip()}
    except Exception as exc:
        return {"returncode": -1, "stdout": "", "stderr": str(exc)}


def system_memory() -> dict[str, Any]:
    try:
        import psutil

        vm = psutil.virtual_memory()
        return {
            "total_gb": round(vm.total / 1024**3, 2),
            "available_gb": round(vm.available / 1024**3, 2),
            "percent_used": vm.percent,
        }
    except Exception as exc:
        return {"error": str(exc)}


def cuda_info() -> dict[str, Any]:
    info: dict[str, Any] = {"torch_available": package_version("torch") is not None}
    try:
        import torch

        info["cuda_available"] = torch.cuda.is_available()
        info["cuda_device_count"] = torch.cuda.device_count()
        if torch.cuda.is_available():
            prop = torch.cuda.get_device_properties(0)
            info["gpu_name"] = prop.name
            info["gpu_memory_gb"] = round(prop.total_memory / 1024**3, 2)
            info["allocated_gb"] = round(torch.cuda.memory_allocated(0) / 1024**3, 2)
            info["reserved_gb"] = round(torch.cuda.memory_reserved(0) / 1024**3, 2)
    except Exception as exc:
        info["error"] = str(exc)
    return info


def pagefile_info() -> dict[str, Any]:
    # CIM reads may fail depending on permissions/localized Windows; keep advice usable either way.
    result = run_ps("Get-CimInstance Win32_PageFileUsage | Select-Object Name,AllocatedBaseSize,CurrentUsage,PeakUsage | ConvertTo-Json -Compress")
    if result["returncode"] != 0 or not result["stdout"]:
        return {
            "available": False,
            "error": result.get("stderr") or "No Win32_PageFileUsage output",
            "manual_check": "控制面板 -> 系统 -> 高级系统设置 -> 性能设置 -> 高级 -> 虚拟内存",
        }
    try:
        parsed = json.loads(result["stdout"])
    except Exception:
        parsed = result["stdout"]
    return {"available": True, "raw": parsed}


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def check_tokenizer_config(model_path: str) -> dict[str, Any]:
    result: dict[str, Any] = {"model_path": model_path, "config_load": "not_run", "tokenizer_load": "not_run"}
    try:
        from transformers import AutoConfig, AutoTokenizer

        cfg = AutoConfig.from_pretrained(model_path, local_files_only=True, trust_remote_code=False)
        result["config_load"] = "ok"
        result["model_type"] = getattr(cfg, "model_type", None)
        result["hidden_size"] = getattr(cfg, "hidden_size", None)
        tok = AutoTokenizer.from_pretrained(model_path, local_files_only=True, trust_remote_code=False)
        result["tokenizer_load"] = "ok"
        result["vocab_size"] = len(tok)
    except Exception as exc:
        result["error"] = str(exc)
        result["traceback"] = traceback.format_exc()
    return result


def attempt_model_load(model_path: str, device_map: str | None) -> dict[str, Any]:
    result: dict[str, Any] = {"attempted": True, "device_map": device_map, "status": "started"}
    try:
        import torch
        from transformers import AutoModelForCausalLM

        kwargs: dict[str, Any] = {
            "dtype": torch.float16,
            "low_cpu_mem_usage": True,
            "local_files_only": True,
            "trust_remote_code": False,
        }
        if device_map:
            kwargs["device_map"] = device_map
        AutoModelForCausalLM.from_pretrained(model_path, **kwargs)
        result["status"] = "loaded"
    except Exception as exc:
        text = f"{type(exc).__name__}: {exc}"
        result["status"] = "failed"
        result["error"] = text
        result["os_error_1455"] = "1455" in text or "页面文件太小" in text
        result["traceback"] = traceback.format_exc()
    return result


def write_markdown(report: dict[str, Any]) -> None:
    lines = [
        "# WolfLens agent_v1 Training Memory Diagnosis",
        "",
        f"- Generated at: `{report['generated_at']}`",
        f"- Python: `{report['python']['version']}`",
        f"- Platform: `{report['python']['platform']}`",
        f"- CUDA available: `{report['cuda'].get('cuda_available')}`",
        f"- GPU: `{report['cuda'].get('gpu_name')}` / `{report['cuda'].get('gpu_memory_gb')} GB`",
        f"- System RAM available: `{report['system_memory'].get('available_gb')} GB`",
        f"- Model path: `{report['model']['model_path']}`",
        f"- Config/tokenizer: `{report['model'].get('config_load')}` / `{report['model'].get('tokenizer_load')}`",
        f"- Model load attempted: `{report['model_load'].get('attempted')}`",
        f"- OSError 1455 seen: `{report['known_failure'].get('os_error_1455') or report['model_load'].get('os_error_1455')}`",
        "",
        "## Recommendation",
        "",
        report["recommendation"],
    ]
    (OUT_DIR / "memory_diagnosis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--attempt-model-load", action="store_true", help="actually try loading the 1.5B model; can fail with OSError 1455")
    args = parser.parse_args()
    config = load_config()
    model_path = str(config["base_model"])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    known_status = OUT_DIR / "training_status.json"
    known_failure: dict[str, Any] = {}
    if known_status.exists():
        try:
            known = json.loads(known_status.read_text(encoding="utf-8"))
            known_failure = {
                "status": known.get("status"),
                "reason": known.get("reason"),
                "os_error_1455": "1455" in str(known.get("reason", "")) or "页面文件太小" in str(known.get("reason", "")),
            }
        except Exception:
            pass
    model_load = {"attempted": False, "status": "skipped_by_default", "reason": "User requested not to run 1.5B in this turn."}
    if args.attempt_model_load:
        model_load = attempt_model_load(model_path, device_map="cuda")
    report = {
        "generated_at": utc_now(),
        "python": {"version": sys.version, "platform": platform.platform()},
        "packages": {name: package_version(name) for name in ("torch", "transformers", "peft", "trl", "accelerate", "bitsandbytes")},
        "cuda": cuda_info(),
        "system_memory": system_memory(),
        "pagefile": pagefile_info(),
        "config": {
            "path": str(CONFIG_PATH),
            "memory_safe_mode": config.get("memory_safe_mode"),
            "max_seq_length": config.get("max_seq_length"),
            "max_seq_length_fallbacks": config.get("max_seq_length_fallbacks"),
            "fallback_base_models": config.get("fallback_base_models"),
        },
        "model": check_tokenizer_config(model_path),
        "model_load": model_load,
        "known_failure": known_failure,
        "recommendation": (
            "Do not block product work on LoRA. Use agent_v1 local_profile now. For 1.5B training on Windows, "
            "increase page file to 32768-65536 MB, close memory-heavy apps, or use WSL2/Linux CUDA/cloud GPU. "
            "No 0.5B fallback should be used for this smoke."
        ),
    }
    (OUT_DIR / "memory_diagnosis.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_markdown(report)
    print(json.dumps({"status": "ok", "json": str(OUT_DIR / "memory_diagnosis.json"), "md": str(OUT_DIR / "memory_diagnosis.md")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
