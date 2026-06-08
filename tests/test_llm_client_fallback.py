from wolflens.llm_client import LLMClient


def test_deepseek_missing_key_uses_rule_fallback(monkeypatch) -> None:
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("WOLFLENS_LLM_MODEL", "deepseek-v4-flash")

    status = LLMClient().status()

    assert status["available"] is False
    assert status["provider"] == "none"
    assert status["runtime"] == "rule_fallback"
    assert "not configured" in status["fallback_reason"]


def test_deepseek_key_selects_deepseek_provider(monkeypatch) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("WOLFLENS_LLM_MODEL", "deepseek-v4-flash")

    status = LLMClient().status()

    assert status["available"] is True
    assert status["provider"] == "deepseek"
    assert status["model"] == "deepseek-v4-flash"
    assert status["base_url"] == "https://api.deepseek.com"
