from difflib import SequenceMatcher

from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


def test_four_players_get_distinct_profile_and_advice_shapes() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 表水后追问 P4 为什么不回应查杀。"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P2", content="P2 反打 P1，说P1把焦点推太快。"),
        GameEvent(event_id="S5", round_id=1, phase="speech", actor="P5", content="P5 末置收束，建议先票压 P4。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P2", target="P1", content="P2 投 P1"),
        GameEvent(event_id="V5", round_id=1, phase="vote", actor="P5", target="P4", content="P5 投 P4"),
        GameEvent(event_id="D8", round_id=1, phase="death", target="P8", content="夜里 P8死亡", metadata={"display_phase": "night", "phase_id": "N1"}),
        GameEvent(event_id="S6", round_id=2, phase="speech", actor="P5", content="P5 说 P8 夜死后要回看 P1 昨天的票。"),
    ]
    players = ("P1", "P2", "P5", "P8")
    bundle = StyleRealizer().build_outputs(
        {player: PlayerAdvice(player_id=player) for player in players},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=events,
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )
    texts = [bundle["players"][player]["natural_text"] for player in players]
    tag_sets = [tuple(bundle["players"][player]["plan"].get("strategy_profile", {}).get("style_tags", [])) for player in players]

    assert len(set(tag_sets)) >= 3
    for player, text in zip(players, texts):
        assert player in text
        assert any(other in text for other in ("P1", "P2", "P4", "P5", "P8") if other != player)
        assert "收益" in text
        assert "风险" in text

    similarities = [
        SequenceMatcher(None, a, b).ratio()
        for i, a in enumerate(texts)
        for b in texts[i + 1:]
    ]
    assert max(similarities) < 0.88
