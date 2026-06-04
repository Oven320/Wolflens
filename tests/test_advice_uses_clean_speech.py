from wolflens.player_profile import build_player_profile
from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_fragment_speech_is_not_used_as_advice_evidence() -> None:
    events = [
        GameEvent(
            event_id="S0",
            round_id=1,
            phase="speech",
            actor="P1",
            content="P1在",
            metadata={"exclude_from_advice": True, "parse_warning": "fragment_speech"},
        ),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P5", content="P5 追问 P1 为什么投P4。"),
    ]
    profile = build_player_profile(events, "P1")
    result = StyleRealizer().build_outputs(
        {"P1": PlayerAdvice(player_id="P1")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=events,
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )["players"]["P1"]
    joined = result["natural_text"] + str(result["detail_steps"])

    assert profile.get("clean_speeches", []) == []
    assert "P1在" not in joined
    assert "P4" in joined or "P5" in joined
    assert "收益" in joined
    assert "风险" in joined
