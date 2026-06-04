from wolflens.parser import GameParser


def test_opening_first_night_is_normalized_to_n0_and_timeline_order_is_canonical() -> None:
    text = """
第一夜 平安夜。
第一天 P1: 我先表水。
夜里 P5死亡。
第二天 P3: 我回头看 P4 票型。
第二夜 P8死亡。
"""
    parser = GameParser()
    phases = parser.detect_text_phases(text)

    assert [phase["phase_id"] for phase in phases] == ["N0", "D1", "N1", "D2", "N2"]


def test_events_keep_later_day_and_night_rounds() -> None:
    text = """
第一夜 平安夜。
第一天 P1: 我先表水。
夜里 P5死亡。
第二天 P3: 我回头看 P4 票型。
第二夜 P8死亡。
"""
    events = GameParser().parse_text_result(text).events
    phase_by_content = {event.content: event.metadata.get("phase_id") for event in events}

    assert phase_by_content["我先表水。"] == "D1"
    assert phase_by_content["夜里 P5死亡。"] == "N1"
    assert phase_by_content["我回头看 P4 票型。"] == "D2"
    assert phase_by_content["P8死亡。"] == "N2"
