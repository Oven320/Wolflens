import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "examples_bootstrap_v2" / "boot_v2_001_6p_standard_good_win.json"
REWRITTEN = ROOT / "data" / "examples_human_style_v1" / "boot_v2_001_6p_standard_good_win.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _public_facts(text: str) -> list[str]:
    facts = []
    for line in text.splitlines():
        line = line.strip()
        if (
            line.startswith("投票时")
            or "被放逐出局" in line
            or line.startswith("夜里")
            or line.startswith("游戏结束")
        ):
            facts.append(line)
    return facts


def test_human_style_rewrite_preserves_public_game_facts() -> None:
    source = _load(SOURCE)
    rewritten = _load(REWRITTEN)

    assert rewritten["record_type"] == "ExampleInput"
    assert rewritten["players"] == source["players"]
    assert rewritten["board_config"] == source["board_config"]
    assert rewritten["win_condition"] == source["win_condition"]
    assert rewritten["has_sheriff"] == source["has_sheriff"]
    assert _public_facts(rewritten["public_text"]) == _public_facts(source["public_text"])
    assert "hidden_truth" not in rewritten
    assert "assistant_answer" not in rewritten
    assert "messages" not in rewritten

