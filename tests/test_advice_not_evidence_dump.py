from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_player_advice_is_not_evidence_dump() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 表水自己是平民，先问 P4 为什么不回应查杀。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
    ]
    result = StyleRealizer().build_outputs(
        {"P1": PlayerAdvice(player_id="P1")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=events,
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )["players"]["P1"]
    joined = result["natural_text"] + str(result["detail_steps"]) + result["copyable_script"]

    banned = ["他至少说过", "公开记录是", "和 P1 直接相关", "和P1直接相关"]
    assert all(phrase not in joined for phrase in banned)
    assert "P1" in joined
    assert "P4" in joined
    assert "风险" in joined
    assert "收益" in joined
