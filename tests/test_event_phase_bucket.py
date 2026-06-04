from wolflens.parser import GameParser
from wolflens.player_state import compute_player_state_by_phase


def test_day_and_night_event_buckets_are_separate() -> None:
    text = """
第一夜 预言家查验P2，守卫守护P3，女巫救P4。
第一天 P1: 我跳预言家查杀P4。
P2投P4，P3投P4，P5投P4。
P4被放逐。
夜里 P5死亡。
第二天 P6白狼王自爆带走P8。
第二夜 P9死亡。
"""
    events = GameParser().parse_text_result(text).events
    by_action_target = {(event.metadata.get("action"), event.target): event for event in events}
    by_content = {event.content: event for event in events}

    assert by_action_target[("check", "P2")].phase == "night"
    assert by_action_target[("check", "P2")].metadata["phase_id"] == "N0"
    assert by_action_target[("protect", "P3")].metadata["phase_id"] == "N0"
    assert by_action_target[("save", "P4")].metadata["phase_id"] == "N0"
    assert by_content["我跳预言家查杀P4。"].phase == "speech"
    assert by_content["我跳预言家查杀P4。"].metadata["phase_id"] == "D1"
    assert by_content["P4被放逐。"].metadata["phase_id"] == "D1"
    assert by_content["夜里 P5死亡。"].metadata["phase_id"] == "N1"
    assert by_content["P6白狼王自爆带走P8。"].metadata["phase_id"] == "D2"
    assert by_content["P9死亡。"].metadata["phase_id"] == "N2"


def test_wolf_king_self_explode_and_take_have_different_death_reasons() -> None:
    events = GameParser().parse_text_result("第二天 P6白狼王自爆带走P8。").events
    state = compute_player_state_by_phase(events, [f"P{i}" for i in range(1, 13)])

    assert state["death_records"]["P6"]["death_type"] == "wolf_king_explode"
    assert state["death_records"]["P8"]["death_type"] == "wolf_king_take"
