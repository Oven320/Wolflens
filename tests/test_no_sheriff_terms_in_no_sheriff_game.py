from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_no_sheriff_game_player_advice_has_no_sheriff_terms() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 跳预言家，查杀 P4。"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P4", content="P4 对跳预言家，给 P2 金水。"),
    ]
    result = StyleRealizer().build_outputs(
        {"P1": PlayerAdvice(player_id="P1")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=events,
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )["players"]["P1"]

    joined = result["natural_text"] + result["copyable_script"] + str(result["detail_steps"])
    assert "警徽流" not in joined
    assert "警长归票" not in joined
    assert "上警" not in joined
