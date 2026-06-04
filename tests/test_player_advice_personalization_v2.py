from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def _events() -> list[GameEvent]:
    return [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 跳预言家，查杀 P4，要求后置位聊清楚站边。"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P3", content="P3 说先不站死 P1，想听 P4 怎么回应查杀。"),
        GameEvent(event_id="S3", round_id=1, phase="speech", actor="P6", content="P6 表水自己是平民，觉得 P3 留了回旋空间。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P3", target="P4", content="P3 投 P4"),
        GameEvent(event_id="V3", round_id=1, phase="vote", actor="P6", target="P3", content="P6 投 P3"),
    ]


def test_selected_player_advice_differs_for_three_players() -> None:
    realizer = StyleRealizer()
    players = {
        player: PlayerAdvice(player_id=player)
        for player in ("P1", "P3", "P6")
    }
    bundle = realizer.build_outputs(
        players,
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=_events(),
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )

    texts = {
        player: bundle["players"][player]["natural_text"]
        for player in players
    }
    assert len(set(texts.values())) == 3
    for player, text in texts.items():
        assert player in text


def test_information_poor_player_gets_information_insufficient_advice() -> None:
    realizer = StyleRealizer()
    result = realizer.build_outputs(
        {"P5": PlayerAdvice(player_id="P5")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=_events(),
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )["players"]["P5"]

    joined = result["natural_text"] + str(result["detail_steps"])
    assert "P5" in joined
    assert "信息量" in joined
    assert "全局复盘" not in joined
