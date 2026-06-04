from wolflens.player_profile import build_player_profile
from wolflens.schema import GameEvent


def test_strategy_profile_tags_differ_by_player_behavior() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 表水自己是平民，先听后置位。"),
        GameEvent(event_id="S2", round_id=1, phase="speech", actor="P2", content="P2 追问 P1 为什么不站边。"),
        GameEvent(event_id="S3", round_id=1, phase="speech", actor="P5", content="P5 末置收束，建议票压 P3。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P2", target="P3", content="P2 投 P3"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P5", target="P3", content="P5 投 P3"),
        GameEvent(event_id="D1", round_id=1, phase="death", target="P4", content="夜里 P4死亡", metadata={"display_phase": "night", "phase_id": "N1"}),
    ]

    p1 = build_player_profile(events, "P1")
    p3 = build_player_profile(events, "P3")
    p4 = build_player_profile(events, "P4")
    p5 = build_player_profile(events, "P5")

    assert "前置表水位" in p1["style_tags"]
    assert "被抗推位" in p3["style_tags"]
    assert "早死信息位" in p4["style_tags"]
    assert "末置收束位" in p5["style_tags"]
    assert len({tuple(p["style_tags"]) for p in (p1, p3, p4, p5)}) == 4
