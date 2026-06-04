from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_advice_does_not_use_current_template_phrases() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 表水后追问 P4 为什么不回应查杀。"),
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

    banned = [
        "这局不是单纯旁观位",
        "D1首置位表达位",
        "他至少说过",
        "公开记录是",
        "做得好的地方是有主动表达",
        "稳妥选择是先回应点到自己的人",
        "直接相关记录是",
    ]
    assert all(phrase not in joined for phrase in banned)
