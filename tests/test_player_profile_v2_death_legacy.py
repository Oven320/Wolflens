from pathlib import Path

from wolflens.advisor_agent_v1 import generate_review_advice_agent_v1
from wolflens.parser import GameParser
from wolflens.player_profile_v2 import build_player_profile_v2
from wolflens.schema import GameConfig


ROOT = Path(__file__).resolve().parents[1]


def test_night_dead_player_gets_legacy_advice_not_next_round():
    text = (ROOT / "data/eval_cases_human_style_v1/case_9p_standard/input.txt").read_text(encoding="utf-8")
    parsed = GameParser().parse_result(text, input_format="text")
    profile = build_player_profile_v2(
        parsed.events,
        "P7",
        [f"P{i}" for i in range(1, 10)],
        has_sheriff=True,
        game_text=text,
    )
    assert profile["legacy_info"]

    output = generate_review_advice_agent_v1(
        text,
        "P7",
        GameConfig(players=[f"P{i}" for i in range(1, 10)], roles={}, has_sheriff=True),
    )
    personal = output["selected_player_advice"]
    combined = personal["phenomenon"] + personal["analysis"] + personal["advice"]
    assert "下一轮 P7" not in combined
    assert "P7 下一轮" not in combined
    assert "警徽" in combined
