from app import build_full_timeline_phases
from wolflens.schema import GameEvent


def test_full_timeline_phases_preserve_tabs_after_event_slice_changes() -> None:
    game_text = "第零夜平安夜。\n第一天 P1 发言。\n第一夜 P2 死亡。\n第二天 P3 发言。"
    events = [
        GameEvent(event_id="E1", round_id=0, phase="death", target="P0", content="第零夜平安夜"),
        GameEvent(event_id="E2", round_id=1, phase="speech", actor="P1", content="P1 发言"),
        GameEvent(event_id="E3", round_id=1, phase="death", target="P2", content="夜里 P2 死亡"),
        GameEvent(event_id="E4", round_id=2, phase="speech", actor="P3", content="P3 发言"),
    ]
    initial = build_full_timeline_phases(game_text, events)
    sliced_events = [events[1]]
    after_click = build_full_timeline_phases(game_text, sliced_events, previous=initial)

    assert len(after_click) == len(initial)
    assert [(p["round"], p["phase"]) for p in after_click] == [(p["round"], p["phase"]) for p in initial]
