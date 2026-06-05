from pathlib import Path

from wolflens.parser import GameParser
from wolflens.player_profile_v2 import build_player_profile_v2


ROOT = Path(__file__).resolve().parents[1]


def test_9p_p7_profile_identifies_sheriff_seer_death_badge_flow():
    text = (ROOT / "data/eval_cases_human_style_v1/case_9p_standard/input.txt").read_text(encoding="utf-8")
    parsed = GameParser().parse_result(text, input_format="text")
    profile = build_player_profile_v2(
        parsed.events,
        "P7",
        [f"P{i}" for i in range(1, 10)],
        has_sheriff=True,
        game_text=text,
    )

    assert profile["sheriff_status"]["is_sheriff"] is True
    assert "警长位" in profile["style_tags"]
    assert "预言家对跳位" in profile["style_tags"]
    assert "夜死信息位" in profile["style_tags"]
    assert "警徽流遗留位" in profile["style_tags"]
    assert profile["death_or_exit"]["status"] == "night_kill"
    assert any(item.get("to") == "P3" for item in profile["sheriff_status"]["badge_transfers"])
    assert any("P8" in item for item in profile["legacy_info"])
