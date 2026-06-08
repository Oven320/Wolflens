from __future__ import annotations

import json
import os
from pathlib import Path
import re
from threading import Lock
import time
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
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.api_key = self.deepseek_api_key or self.openai_api_key
        self.provider = "deepseek" if self.deepseek_api_key else ("openai_compatible" if self.openai_api_key else "none")
        self.base_url = (
            os.getenv("DEEPSEEK_BASE_URL")
            or os.getenv("OPENAI_BASE_URL")
            or ("https://api.deepseek.com" if self.deepseek_api_key else "https://api.openai.com/v1")
        ).rstrip("/")
        self.model = (
            os.getenv("WOLFLENS_LLM_MODEL")
            or (os.getenv("DEEPSEEK_MODEL") if self.deepseek_api_key else None)
            or os.getenv("OPENAI_MODEL")
            or ("deepseek-v4-flash" if self.deepseek_api_key else "gpt-4o-mini")
        )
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
        self.last_call_info: dict[str, Any] = {}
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
            fallback_reason = "" if self.api_key else "no_api_key: DEEPSEEK_API_KEY or OPENAI_API_KEY is not configured"
        return {
            "available": self.available,
            "model": model,
            "base_url": self.base_url if self.api_key else "",
            "provider": self.provider,
            "model_mode": self.model_mode,
            "agent_mode": self.agent_mode,
            "runtime": runtime,
            "adapter_path": str(self.adapter_path),
            "adapter_exists": adapter_exists,
            "fallback_reason": fallback_reason,
            "last_call": self.last_call_info,
        }

    def chat_json(self, system: str, user: str, timeout: int = 30) -> dict[str, Any] | None:
        """Call the existing OpenAI-compatible path used by pipeline sub-agents."""

        return self._chat_json_remote(system, user, timeout)

    def chat_json_configured(
        self,
        system: str,
        user: str,
        *,
        model: str | None = None,
        temperature: float = 0.2,
        timeout: int = 30,
        thinking: bool | None = None,
        reasoning_effort: str | None = None,
    ) -> dict[str, Any] | None:
        """Call the remote OpenAI-compatible endpoint with per-agent settings."""

        return self._chat_json_remote(
            system,
            user,
            timeout,
            model=model,
            temperature=temperature,
            thinking=thinking,
            reasoning_effort=reasoning_effort,
        )

    def chat_sft_review_json(self, system: str, user: str, timeout: int = 60) -> dict[str, Any] | None:
        """Call the verified30 full-review adapter without changing sub-agent schemas."""

        if self.local_adapter_available:
            local_result = self._chat_json_local(system, user)
            if local_result is not None:
                return local_result
        return self._chat_json_remote(system, user, timeout)

    def _chat_json_remote(
        self,
        system: str,
        user: str,
        timeout: int,
        *,
        model: str | None = None,
        temperature: float = 0.2,
        thinking: bool | None = None,
        reasoning_effort: str | None = None,
    ) -> dict[str, Any] | None:
        if not self.api_key:
            self.last_call_info = self._call_info(
                model=model or self.model,
                called=False,
                status="fallback",
                error_type="no_api_key",
            )
            return None
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": model or self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }
        if thinking is not None:
            payload["thinking"] = {"type": "enabled" if thinking else "disabled"}
        if reasoning_effort:
            payload["reasoning_effort"] = reasoning_effort
        started = time.perf_counter()
        try:
            response = requests.post(
                url,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=timeout,
            )
            latency_ms = int((time.perf_counter() - started) * 1000)
            response.raise_for_status()
            body = response.json()
            content = body["choices"][0]["message"]["content"]
            self.last_call_info = self._call_info(
                model=model or self.model,
                called=True,
                status="ok",
                latency_ms=latency_ms,
                token_usage=body.get("usage") or {},
            )
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                self.last_call_info.update({"status": "fallback", "error_type": "json_error", "response_preview": str(content)[:120]})
                return None
        except requests.Timeout:
            self.last_call_info = self._call_info(
                model=model or self.model,
                called=True,
                status="fallback",
                error_type="timeout",
                latency_ms=int((time.perf_counter() - started) * 1000),
            )
            return None
        except requests.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else None
            self.last_call_info = self._call_info(
                model=model or self.model,
                called=True,
                status="fallback",
                error_type=self._http_error_type(status_code),
                http_status=status_code,
                latency_ms=int((time.perf_counter() - started) * 1000),
                response_preview=(exc.response.text[:160] if exc.response is not None else ""),
            )
            return None
        except requests.RequestException as exc:
            self.last_call_info = self._call_info(
                model=model or self.model,
                called=True,
                status="fallback",
                error_type="request_error",
                latency_ms=int((time.perf_counter() - started) * 1000),
                response_preview=str(exc)[:160],
            )
            return None
        except Exception as exc:
            self.last_call_info = self._call_info(
                model=model or self.model,
                called=True,
                status="fallback",
                error_type="unknown_error",
                latency_ms=int((time.perf_counter() - started) * 1000),
                response_preview=str(exc)[:160],
            )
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

    def _call_info(
        self,
        *,
        model: str,
        called: bool,
        status: str,
        error_type: str = "",
        latency_ms: int | None = None,
        token_usage: dict[str, Any] | None = None,
        http_status: int | None = None,
        response_preview: str = "",
    ) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "base_url": self.base_url if self.api_key else "",
            "model": model,
            "called": called,
            "status": status,
            "error_type": error_type,
            "latency_ms": latency_ms,
            "token_usage": token_usage or {},
            "http_status": http_status,
            "response_preview": response_preview,
        }

    @staticmethod
    def _http_error_type(status_code: int | None) -> str:
        if status_code == 401:
            return "auth_failed"
        if status_code == 402:
            return "insufficient_balance"
        if status_code == 404:
            return "model_not_found"
        if status_code:
            return f"http_{status_code}"
        return "http_error"
