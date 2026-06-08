from pathlib import Path


def test_output_page_exposes_feedback_controls_without_pipeline_changes() -> None:
    source = Path("app.py").read_text(encoding="utf-8")

    assert "👍 有用" in source
    assert "👎 不准" in source
    assert "✏️ 修改" in source
    assert "⚠️ 证据不足" in source
    assert "记住这种改法" in source
    assert "feedback_overrides" in source
    assert "run_from_events(" in source
    assert "编辑建议" in source
    assert "仅本局使用" in source
    assert "作为同类建议风格参考" in source


def test_feedback_trace_is_in_developer_diagnostics() -> None:
    source = Path("app.py").read_text(encoding="utf-8")

    assert "feedback_trace" in source
    assert "feedback_applied" in source
    assert "feedback_warnings" in source
    assert "user_modified_outputs" in source
