from wolflens.parser import GameParser
from wolflens.player_state import compute_player_state_by_phase
from wolflens.schema import GameEvent
from wolflens.state_tracker import StateTracker
from wolflens.ui_components import _compute_alive_dead_for_phase, build_board_players, generate_werewolf_circle_svg


def _event(
    event_id: str,
    content: str,
    *,
    target: str | None = None,
    actor: str | None = None,
    round_id: int = 1,
) -> GameEvent:
    return GameEvent(
        event_id=event_id,
        round_id=round_id,
        phase="death",
        actor=actor,
        target=target,
        content=content,
        public=True,
    )


def test_public_death_types_cover_exile_night_take_shot_and_poison() -> None:
    parsed = GameParser().parse_text_result(
        "12人局。第一天 P1白天被投出。夜里P5死亡。"
        "P4白狼王自爆带走P8。猎人P6开枪带走P2。女巫毒死P7。"
    )

    state = StateTracker().track(parsed.config, parsed.events)
    deaths = {record["player"]: record["death_type"] for record in state.deaths}

    assert deaths["P1"] == "day_exile"
    assert deaths["P5"] == "night_kill"
    assert deaths["P4"] == "wolf_king_explode"
    assert deaths["P8"] == "wolf_king_take"
    assert deaths["P2"] == "hunter_shot"
    assert deaths["P7"] == "poison"
    assert {"P1", "P2", "P4", "P5", "P7", "P8"}.issubset(state.dead_players)


def test_day_exile_is_visible_immediately_and_is_not_labeled_night_death() -> None:
    exile = _event("E1", "P1白天被投出", target="P1")
    phases = [
        {"round": 0, "phase": "night"},
        {"round": 1, "phase": "day"},
        {"round": 1, "phase": "night"},
    ]

    assert _compute_alive_dead_for_phase(1, phases, [exile]) == {"P1"}
    svg = generate_werewolf_circle_svg(
        players=["P1", "P2"],
        alive=["P2"],
        dead=["P1"],
        frame_events=[exile],
        phase="day",
    )
    assert "放逐" in svg
    assert "夜死" not in svg


def test_wolf_king_take_marks_both_players_dead() -> None:
    event = _event("E1", "P4白狼王自爆带走P8", actor="P4", target="P8")
    state = compute_player_state_by_phase([event], [f"P{i}" for i in range(1, 13)])

    assert {"P4", "P8"}.issubset(state["dead_players"])
    assert state["death_records"]["P4"]["death_type"] == "wolf_king_explode"
    assert state["death_records"]["P8"]["death_type"] == "wolf_king_take"


def test_vote_tally_infers_only_one_day_exile_and_keeps_voters_alive() -> None:
    events = [
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P2", target="P4", content="P2 投 P4"),
        GameEvent(event_id="V3", round_id=1, phase="vote", actor="P3", target="P5", content="P3 投 P5"),
    ]
    players = [f"P{i}" for i in range(1, 7)]
    state = compute_player_state_by_phase(events, players)

    assert state["dead_players"] == ["P4"]
    assert state["death_records"]["P4"]["death_type"] == "day_exile"
    assert state["death_records"]["P4"]["inferred_from_votes"] is True
    assert {"P1", "P2", "P3"}.issubset(state["alive_players"])


def test_vote_tie_does_not_create_multiple_exiles() -> None:
    events = [
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P2", target="P5", content="P2 投 P5"),
    ]
    state = compute_player_state_by_phase(events, [f"P{i}" for i in range(1, 7)])

    assert state["dead_players"] == []
    assert state["warnings"]


def test_board_player_count_is_bounded_by_configured_board() -> None:
    for count in (6, 9, 12):
        players, warning = build_board_players([], str(count), player_count=count)
        assert len(players) == count
        assert warning is None

    players, warning = build_board_players(
        [GameEvent(event_id="E1", round_id=1, phase="speech", actor="P13", content="误录入")],
        "12",
        configured_players=[f"P{i}" for i in range(1, 14)],
        player_count=12,
    )
    assert len(players) == 12
    assert "P13" not in players
    assert warning is None


def test_custom_board_player_count_controls_ring_size() -> None:
    players, warning = build_board_players([], "custom", player_count=14)

    assert len(players) == 14
    assert players[0] == "P1"
    assert players[-1] == "P14"
    assert warning is None
