from __future__ import annotations

import json
import os
from typing import Any

import requests


class LLMClient:
    """Tiny OpenAI-compatible client with a no-key fallback path."""

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def status(self) -> dict[str, str | bool]:
        return {
            "available": self.available,
            "model": self.model if self.available else "",
            "base_url": self.base_url if self.available else "",
        }

    def chat_json(self, system: str, user: str, timeout: int = 30) -> dict[str, Any] | None:
        if not self.available:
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
