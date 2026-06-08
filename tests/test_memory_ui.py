from pathlib import Path


def test_memory_ui_has_save_delete_and_boundary_copy() -> None:
    app_source = Path("app.py").read_text(encoding="utf-8")

    assert "保存对局" in app_source
    assert "导出报告" in app_source
    assert app_source.index("保存对局") < app_source.index("导出报告")
    assert "delete_game_memory" in app_source
    assert "历史画像只用于复盘风格参考，不直接参与本局身份判断" in app_source
    assert "行为概览" not in app_source
    assert "已观察到的模式" not in app_source
    assert "representative_evidence" in app_source
    assert "[:3]" in app_source
    assert "调试信息 / 证据来源" in app_source


def test_gitignore_excludes_local_memory_dir() -> None:
    gitignore = Path(".gitignore").read_bytes().decode("utf-8", errors="ignore")
    assert "data/memory/" in gitignore
