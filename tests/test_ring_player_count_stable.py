from app import build_full_timeline_phases
from wolflens.parser import GameParser
from wolflens.ui_components import build_board_players, get_correction_phase_events


def test_nine_player_ring_stays_nine_across_phase_clicks() -> None:
    text = """
9人局。
第一夜 平安夜。
第一天 P1: 表水。P2: 表水。P3: 表水。P4: 表水。P5: 表水。P6: 表水。
夜里 P5死亡。
第二天 P1: 继续聊P2。
"""
    events = GameParser().parse_text_result(text).events
    phases = build_full_timeline_phases(text, events)

    for phase in phases:
        phase_events = get_correction_phase_events(phase, events)
        players, warning = build_board_players(phase_events, "9", configured_players=[f"P{i}" for i in range(1, 10)], player_count=9)
        assert len(players) == 9
        assert warning is None


def test_twelve_player_ring_ignores_fake_actor_and_current_phase_subset() -> None:
    text = "12人局。P2在第1天补充表水：先解释上一票。P10: 我是后置位。"
    events = GameParser().parse_text_result(text).events
    players, warning = build_board_players(events, "12", configured_players=[f"P{i}" for i in range(1, 13)], player_count=12)

    assert len(players) == 12
    assert players == [f"P{i}" for i in range(1, 13)]
    assert warning is None
