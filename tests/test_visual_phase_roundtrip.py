from app import build_full_timeline_phases
from wolflens.parser import GameParser
from wolflens.ui_components import get_correction_phase_events


def test_visual_phase_roundtrip_keeps_phase_list_and_filters_events() -> None:
    text = """
第一夜 平安夜。
第一天 P1: 我先表水。P2投P4，P3投P4，P5投P4。P4被放逐。
夜里 P5死亡。
第二天 P3: 我回头看 P4 票型。P6投P3。
第二夜 P8死亡。
"""
    events = GameParser().parse_text_result(text).events
    phases = build_full_timeline_phases(text, events)
    after_click = build_full_timeline_phases(text, [event for event in events if event.round_id == 1], previous=phases)

    assert [phase["phase_id"] for phase in after_click] == ["N0", "D1", "N1", "D2", "N2"]

    d1 = next(phase for phase in phases if phase["phase_id"] == "D1")
    n1 = next(phase for phase in phases if phase["phase_id"] == "N1")
    d2 = next(phase for phase in phases if phase["phase_id"] == "D2")
    n2 = next(phase for phase in phases if phase["phase_id"] == "N2")

    assert any("我先表水" in event.content for event in get_correction_phase_events(d1, events))
    assert not any("回头看" in event.content for event in get_correction_phase_events(d1, events))
    assert any("P5死亡" in event.content for event in get_correction_phase_events(n1, events))
    assert not any("P8死亡" in event.content for event in get_correction_phase_events(n1, events))
    assert any("回头看" in event.content for event in get_correction_phase_events(d2, events))
    assert any("P8死亡" in event.content for event in get_correction_phase_events(n2, events))
