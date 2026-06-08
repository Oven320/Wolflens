from __future__ import annotations

import json
import os
import sys
import time
from typing import Any

import requests


def classify_status(status_code: int | None) -> str:
    if status_code == 401:
        return "auth_failed"
    if status_code == 402:
        return "insufficient_balance"
    if status_code == 404:
        return "model_not_found"
    if status_code:
        return f"http_{status_code}"
    return "http_error"


def main() -> int:
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
    model = os.getenv("WOLFLENS_LLM_MODEL", "deepseek-v4-flash")
    provider = "deepseek"

    print(f"provider: {provider}")
    print(f"base_url: {base_url}")
    print(f"model: {model}")
    if not api_key:
        print("status: no_api_key")
        return 2

    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Return JSON only."},
            {"role": "user", "content": "用 JSON 返回 {\"ok\": true, \"message\": \"WolfLens live smoke\"}。"},
        ],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }

    started = time.perf_counter()
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload,
            timeout=20,
        )
        latency_ms = int((time.perf_counter() - started) * 1000)
    except requests.Timeout:
        print("status: timeout")
        return 3
    except requests.RequestException as exc:
        print("status: request_error")
        print(f"error: {str(exc)[:160]}")
        return 4

    print(f"latency_ms: {latency_ms}")
    if response.status_code >= 400:
        print(f"status: {classify_status(response.status_code)}")
        print(f"http_status: {response.status_code}")
        print(f"response_text: {response.text[:160]}")
        return 5

    try:
        body = response.json()
        text = body["choices"][0]["message"]["content"]
        usage = body.get("usage") or {}
        json.loads(text)
    except json.JSONDecodeError:
        print("status: json_error")
        print(f"response_text: {str(text)[:80] if 'text' in locals() else response.text[:80]}")
        return 6
    except Exception as exc:
        print("status: response_parse_error")
        print(f"error: {str(exc)[:160]}")
        return 7

    print("status: ok")
    print(f"response_text: {text[:80]}")
    print(f"usage_tokens: {json.dumps(usage, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
