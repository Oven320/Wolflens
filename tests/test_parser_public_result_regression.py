from wolflens.parser import GameParser
from wolflens.phase_normalizer import detect_canonical_phases
from wolflens.player_registry import is_valid_player_label
from wolflens.ui_components import (
    _compute_alive_dead_for_phase,
    _get_arrow_type,
    get_correction_phase_events,
    split_phase_events,
)


def _events(text: str):
    return GameParser().parse_text_result(text).events


def test_day_speech_mentions_out_without_death_event() -> None:
    events = _events("6人局。第一天 P5说P8出局的时候会给好人留一个新的抗推位。")

    assert [event.phase for event in events] == ["speech"]
    assert events[0].actor == "P5"
    assert events[0].target is None
    assert _get_arrow_type(events[0]) is None


def test_day3_speech_mentions_exile_without_death_event() -> None:
    events = _events("6人局。第三天 P3说P2被放逐也不代表前一天票型就不用复查。")

    assert [event.phase for event in events] == ["speech"]
    assert events[0].actor == "P3"
    assert events[0].target is None
    assert _get_arrow_type(events[0]) is None


def test_day2_speech_mentions_packaging_and_pushback_without_death_event() -> None:
    events = _events("6人局。第二天 P6说以后再把自己包装干净，先别乱打抗推位。")

    assert [event.phase for event in events] == ["speech"]
    assert events[0].actor == "P6"
    assert events[0].target is None
    assert _get_arrow_type(events[0]) is None


def test_day3_public_result_exiles_player() -> None:
    text = "6人局。第三天公开结果：P2 4 票，P5 1 票，P2 被放逐。"
    events = _events(text)
    phases = detect_canonical_phases(text, events)

    assert [(event.phase, event.target) for event in events] == [("death", "P2")]
    assert _compute_alive_dead_for_phase(len(phases) - 1, phases, events, [f"P{i}" for i in range(1, 7)]) == {"P2"}


def test_day1_public_result_exiles_player() -> None:
    text = "6人局。第一天公开结果：P4 5 票，P6 2 票，P4 被放逐。"
    events = _events(text)
    phases = detect_canonical_phases(text, events)

    assert [(event.phase, event.target) for event in events] == [("death", "P4")]
    assert _compute_alive_dead_for_phase(len(phases) - 1, phases, events, [f"P{i}" for i in range(1, 7)]) == {"P4"}


def test_fake_player_tokens_are_not_valid_or_rendered_as_relations() -> None:
    for token in ("第三号", "今天", "自己", "票"):
        assert not is_valid_player_label(token)

    events = _events("6人局。第三天 P3说第三号今天号票自己，不要被票型带跑。")
    speeches, votes, relations = split_phase_events(events)

    assert len(speeches) == 1
    assert votes == []
    assert relations == []


def test_visible_phase_does_not_use_future_exile() -> None:
    text = "6人局。第一天 P1说先听发言。第三天公开结果：P2 4 票，P5 1 票，P2 被放逐。"
    events = _events(text)
    phases = detect_canonical_phases(text, events)
    players = [f"P{i}" for i in range(1, 7)]
    day1_index = next(i for i, phase in enumerate(phases) if phase.get("phase_id") == "D1")
    day3_index = next(i for i, phase in enumerate(phases) if phase.get("phase_id") == "D3")

    assert _compute_alive_dead_for_phase(day1_index, phases, events, players) == set()
    assert _compute_alive_dead_for_phase(day3_index, phases, events, players) == {"P2"}
    day1_events = get_correction_phase_events(phases[day1_index], events)
    assert all(event.target != "P2" for event in day1_events if event.phase == "death")
