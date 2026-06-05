from __future__ import annotations

import json
import os
from pathlib import Path
import re
from threading import Lock
from typing import Any

import requests


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ADAPTER_PATH = ROOT / "models" / "wolflens_sft_verified30_lora"
SIMULATED_V1_ADAPTER_PATH = ROOT / "models" / "wolflens_simulated_v1_lora"
BOOTSTRAP_V1_ADAPTER_PATH = ROOT / "models" / "wolflens_bootstrap_v1_lora"
BOOTSTRAP_V2_ADAPTER_PATH = ROOT / "models" / "wolflens_bootstrap_v2_lora"
STANDARD_V1_ADAPTER_PATH = ROOT / "models" / "wolflens_standard_v1_lora"
_LOCAL_RUNTIME: dict[str, Any] = {}
_LOCAL_RUNTIME_LOCK = Lock()


class LLMClient:
    """Tiny OpenAI-compatible client with a no-key fallback path."""

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.model_mode = os.getenv("WOLFLENS_MODEL_MODE", "base").strip().lower() or "base"
        self.agent_mode = os.getenv("WOLFLENS_AGENT_MODE", "local_profile").strip().lower() or "local_profile"
        configured_adapter = os.getenv("WOLFLENS_ADAPTER_PATH") or os.getenv("WOLFLENS_MODEL_ADAPTER_PATH")
        default_adapter = DEFAULT_ADAPTER_PATH
        if self.model_mode == "simulated_v1_sft":
            default_adapter = SIMULATED_V1_ADAPTER_PATH
        elif self.model_mode == "bootstrap_v1_sft":
            default_adapter = BOOTSTRAP_V1_ADAPTER_PATH
        elif self.model_mode == "bootstrap_v2_sft":
            default_adapter = BOOTSTRAP_V2_ADAPTER_PATH
        elif self.model_mode == "standard_v1_sft":
            default_adapter = STANDARD_V1_ADAPTER_PATH
        self.adapter_path = Path(configured_adapter or str(default_adapter)).expanduser()
        self.local_max_new_tokens = int(os.getenv("WOLFLENS_LOCAL_MAX_NEW_TOKENS", "512"))
        adapter_modes = {"sft_verified30", "simulated_v1_sft", "bootstrap_v1_sft", "bootstrap_v2_sft", "standard_v1_sft"}
        if self.model_mode not in {"base", "agent_v1", *adapter_modes}:
            self.model_mode = "base"
        self._adapter_modes = adapter_modes

    @property
    def available(self) -> bool:
        return self.model_mode == "agent_v1" or self.local_adapter_available or bool(self.api_key)

    @property
    def local_adapter_available(self) -> bool:
        return self.model_mode in self._adapter_modes and (self.adapter_path / "adapter_config.json").exists()

    def status(self) -> dict[str, str | bool]:
        adapter_exists = (self.adapter_path / "adapter_config.json").exists()
        if self.local_adapter_available:
            runtime = "local_transformers_lora"
            model = self.adapter_path.name
            fallback_reason = ""
        elif self.model_mode == "agent_v1":
            runtime = f"agent_v1:{self.agent_mode}"
            model = "profile_rule_v1 + agent_v1 local pipeline"
            fallback_reason = "" if self.agent_mode == "local_profile" else "non-local agent modes fall back unless provider/adapter succeeds"
        elif self.model_mode in self._adapter_modes:
            runtime = "openai_compatible" if self.api_key else "rule_fallback"
            model = self.model if self.api_key else ""
            fallback_reason = f"adapter missing: {self.adapter_path}"
        else:
            runtime = "openai_compatible" if self.api_key else "rule_fallback"
            model = self.model if self.api_key else ""
            fallback_reason = "" if self.api_key else "OPENAI_API_KEY is not configured"
        return {
            "available": self.available,
            "model": model,
            "base_url": self.base_url if self.api_key else "",
            "model_mode": self.model_mode,
            "agent_mode": self.agent_mode,
            "runtime": runtime,
            "adapter_path": str(self.adapter_path),
            "adapter_exists": adapter_exists,
            "fallback_reason": fallback_reason,
        }

    def chat_json(self, system: str, user: str, timeout: int = 30) -> dict[str, Any] | None:
        """Call the existing OpenAI-compatible path used by pipeline sub-agents."""

        return self._chat_json_remote(system, user, timeout)

    def chat_sft_review_json(self, system: str, user: str, timeout: int = 60) -> dict[str, Any] | None:
        """Call the verified30 full-review adapter without changing sub-agent schemas."""

        if self.local_adapter_available:
            local_result = self._chat_json_local(system, user)
            if local_result is not None:
                return local_result
        return self._chat_json_remote(system, user, timeout)

    def _chat_json_remote(self, system: str, user: str, timeout: int) -> dict[str, Any] | None:
        if not self.api_key:
            return None
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        try:
            response = requests.post(
                url,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=timeout,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception:
            return None

    def _chat_json_local(self, system: str, user: str) -> dict[str, Any] | None:
        try:
            runtime = self._load_local_runtime()
            tokenizer = runtime["tokenizer"]
            model = runtime["model"]
            torch = runtime["torch"]
            messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
            if hasattr(tokenizer, "apply_chat_template"):
                prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            else:
                prompt = f"system:\n{system}\nuser:\n{user}\nassistant:\n"
            encoded = tokenizer(prompt, return_tensors="pt")
            device = next(model.parameters()).device
            encoded = {key: value.to(device) for key, value in encoded.items()}
            with torch.inference_mode():
                generated = model.generate(
                    **encoded,
                    max_new_tokens=self.local_max_new_tokens,
                    do_sample=False,
                    pad_token_id=tokenizer.eos_token_id,
                )
            text = tokenizer.decode(generated[0][encoded["input_ids"].shape[1] :], skip_special_tokens=True)
            return self._parse_json_text(text)
        except Exception:
            return None

    def _load_local_runtime(self) -> dict[str, Any]:
        cache_key = str(self.adapter_path.resolve())
        with _LOCAL_RUNTIME_LOCK:
            if cache_key in _LOCAL_RUNTIME:
                return _LOCAL_RUNTIME[cache_key]
            import torch
            from peft import PeftConfig, PeftModel
            from transformers import AutoModelForCausalLM, AutoTokenizer

            peft_config = PeftConfig.from_pretrained(self.adapter_path, local_files_only=True)
            tokenizer = AutoTokenizer.from_pretrained(self.adapter_path, local_files_only=True)
            model = AutoModelForCausalLM.from_pretrained(
                peft_config.base_model_name_or_path,
                dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None,
                local_files_only=True,
            )
            model = PeftModel.from_pretrained(model, self.adapter_path, local_files_only=True)
            model.eval()
            runtime = {"torch": torch, "tokenizer": tokenizer, "model": model}
            _LOCAL_RUNTIME[cache_key] = runtime
            return runtime

    @staticmethod
    def _parse_json_text(text: str) -> dict[str, Any] | None:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I | re.S)
        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, flags=re.S)
            if not match:
                return None
            try:
                result = json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
        return result if isinstance(result, dict) else None
