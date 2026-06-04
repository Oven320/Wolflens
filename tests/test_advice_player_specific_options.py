from difflib import SequenceMatcher

from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_player_advice_has_specific_objects_actions_and_options() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 跳预言家查杀 P4，要求后置位聊清楚站边。"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P2", content="P2 表水平民，觉得 P1 报查杀太快，想先听 P4。"),
        GameEvent(event_id="S3", round_id=1, phase="speech", actor="P5", content="P5 末置收束，认为 P2 留回旋太多，建议票先压 P4。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P2", target="P4", content="P2 投 P4"),
        GameEvent(event_id="V3", round_id=1, phase="vote", actor="P5", target="P2", content="P5 投 P2"),
    ]
    bundle = StyleRealizer().build_outputs(
        {player: PlayerAdvice(player_id=player) for player in ("P1", "P2", "P5")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=events,
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )
    texts = [bundle["players"][player]["natural_text"] for player in ("P1", "P2", "P5")]

    for player, text in zip(("P1", "P2", "P5"), texts):
        assert player in text
        assert any(other in text for other in ("P1", "P2", "P4", "P5") if other != player)
        assert any(word in text for word in ("追问", "回应", "投", "表水", "进攻"))
        assert "收益" in text
        assert "风险" in text

    similarities = [
        SequenceMatcher(None, a, b).ratio()
        for i, a in enumerate(texts)
        for b in texts[i + 1:]
    ]
    assert max(similarities) < 0.86
