from pathlib import Path

from wolflens.parser import GameParser
from wolflens.player_profile_v2 import build_player_profile_v2


ROOT = Path(__file__).resolve().parents[1]


def test_sheriff_votes_are_not_exile_pressure_for_p7():
    text = (ROOT / "data/eval_cases_human_style_v1/case_9p_standard/input.txt").read_text(encoding="utf-8")
    parsed = GameParser().parse_result(text, input_format="text")
    profile = build_player_profile_v2(
        parsed.events,
        "P7",
        [f"P{i}" for i in range(1, 10)],
        has_sheriff=True,
        game_text=text,
    )

    assert "P3" in profile["sheriff_status"]["sheriff_votes_received"]
    assert "P5" in profile["sheriff_status"]["sheriff_votes_received"]
    received_voters = {item["actor"] for item in profile["vote_profile"]["exile_votes_received"]}
    assert "P3" not in received_voters
    assert "P5" not in received_voters
    assert profile["pressure_profile"]["pressure_from_sheriff_vote_excluded"] is True
