from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_player_advice_uses_human_replay_tone_v4() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 表水后追问 P4 为什么不回应查杀。"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P4", content="P4 反打 P1，说 P1 借查杀推太快。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P4", target="P1", content="P4 投 P1"),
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
        "做得好的地方是",
        "做得好的地方在于",
        "风险是",
        "稳妥选择是",
        "公开记录是",
    ]
    assert all(phrase not in joined for phrase in banned)
    assert "P1" in joined
    assert "P4" in joined
    assert "投 P4" in joined or "票压到 P4" in joined or "落到 P4" in joined
    assert "收益" in joined
    assert "风险" in joined
    assert "这张牌" in joined or "这票" in joined or "下一轮" in joined

