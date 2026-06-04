from wolflens.llm_client import LLMClient


def test_missing_sft_adapter_falls_back_without_breaking_base(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("WOLFLENS_MODEL_MODE", "sft_verified30")
    monkeypatch.setenv("WOLFLENS_MODEL_ADAPTER_PATH", str(tmp_path / "missing-adapter"))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    status = LLMClient().status()

    assert status["model_mode"] == "sft_verified30"
    assert status["adapter_exists"] is False
    assert status["runtime"] == "rule_fallback"
    assert "adapter missing" in status["fallback_reason"]


def test_missing_bootstrap_v1_adapter_falls_back_without_breaking_base(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("WOLFLENS_MODEL_MODE", "bootstrap_v1_sft")
    monkeypatch.setenv("WOLFLENS_MODEL_ADAPTER_PATH", str(tmp_path / "missing-bootstrap-adapter"))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    status = LLMClient().status()

    assert status["model_mode"] == "bootstrap_v1_sft"
    assert status["adapter_exists"] is False
    assert status["runtime"] == "rule_fallback"
    assert "adapter missing" in status["fallback_reason"]
