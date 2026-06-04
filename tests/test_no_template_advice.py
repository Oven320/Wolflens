from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_evidence_driven_player_advice_is_not_standalone_template() -> None:
    event = GameEvent(
        event_id="S1",
        round_id=1,
        phase="speech",
        actor="P2",
        content="P2 说自己先认 P1 偏真，但要求 P4 解释为什么被查杀后只打情绪。",
    )
    result = StyleRealizer().build_outputs(
        {"P2": PlayerAdvice(player_id="P2")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=[event],
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )["players"]["P2"]

    joined = result["natural_text"] + result["copyable_script"]
    forbidden = ["讲清楚理由", "不要被带节奏", "制造混乱", "解释自己的逻辑"]
    assert all(phrase not in joined for phrase in forbidden)
    assert "P2" in joined
    assert "P4" in joined
