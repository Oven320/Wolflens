from wolflens.player_state import compute_player_state_by_phase
from wolflens.schema import GameEvent


def test_single_day_can_only_infer_one_exile_from_votes() -> None:
    events = [
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
        GameEvent(event_id="V2", round_id=1, phase="vote", actor="P2", target="P4", content="P2 投 P4"),
        GameEvent(event_id="V3", round_id=1, phase="vote", actor="P3", target="P5", content="P3 投 P5"),
        GameEvent(event_id="V4", round_id=1, phase="vote", actor="P6", target="P4", content="P6 投 P4"),
    ]

    state = compute_player_state_by_phase(events, [f"P{i}" for i in range(1, 7)])

    assert state["dead_players"] == ["P4"]
    assert state["death_records"]["P4"]["death_type"] == "day_exile"
    assert "P5" in state["alive_players"]
