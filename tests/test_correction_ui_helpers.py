from wolflens.schema import GameConfig, GameEvent
from wolflens.ui_components import (
    build_board_players,
    generate_werewolf_circle_svg,
    get_correction_phase_events,
    rename_player_references,
    summarize_public_phase_results,
    summarize_speech_event,
    split_phase_events,
)


def _event(
    event_id: str,
    round_id: int,
    phase: str,
    actor: str | None = None,
    target: str | None = None,
    content: str = "",
    public: bool = True,
) -> GameEvent:
    return GameEvent(
        event_id=event_id,
        round_id=round_id,
        phase=phase,
        actor=actor,
        target=target,
        content=content,
        public=public,
        metadata={"source_text": content},
    )


def test_correction_phase_events_hide_future_and_private_events() -> None:
    events = [
        _event("E1", 1, "speech", "P1", content="P1 发言"),
        _event("E2", 1, "vote", "P2", "P1", "P2 投给 P1"),
        _event("E3", 1, "night", "P3", "P1", "私有查验", public=False),
        _event("E3b", 1, "night", "wolf", "P1", "狼人刀 P1", public=True),
        _event("E3c", 1, "death", target="P1", content="P1 死亡", public=True),
        _event("E4", 2, "speech", "P4", content="第二天发言"),
    ]

    day_one = get_correction_phase_events({"round": 1, "phase": "day"}, events)
    night_one = get_correction_phase_events({"round": 1, "phase": "night"}, events)

    assert [event.event_id for event in day_one] == ["E1", "E2"]
    assert [event.event_id for event in night_one] == ["E3c"]


def test_rename_player_updates_config_and_event_references_but_preserves_source() -> None:
    config = GameConfig(
        players=["P1", "P2"],
        roles={"werewolf": 1, "villager": 1},
        hidden_roles={"P1": "seer"},
    )
    events = [
        _event("E1", 1, "speech", "P1", "P2", "P1 认为 P2 可疑"),
        _event("E2", 1, "vote", "P2", "P1", "P2 投给 P1"),
    ]

    renamed_config, renamed_events = rename_player_references(config, events, "P1", "小月")

    assert renamed_config.players == ["小月", "P2"]
    assert renamed_config.hidden_roles == {"小月": "seer"}
    assert renamed_events[0].actor == "小月"
    assert renamed_events[1].target == "小月"
    assert renamed_events[0].metadata["source_text"] == "P1 认为 P2 可疑"


def test_board_players_keep_configured_names_and_pad_missing_seats() -> None:
    players, warning = build_board_players(
        [_event("E1", 1, "speech", "小月", content="先听发言")],
        "6",
        configured_players=["小月", "阿洛"],
    )

    assert warning is None
    assert players[:2] == ["小月", "阿洛"]
    assert len(players) == 6


def test_board_players_follow_explicit_preset_player_count() -> None:
    players, warning = build_board_players(
        [_event("E1", 1, "speech", "P1", content="先听发言")],
        "12",
        configured_players=["P1"],
        player_count=12,
    )

    assert warning is None
    assert len(players) == 12


def test_ring_svg_embeds_chibi_faces_and_current_names() -> None:
    svg = generate_werewolf_circle_svg(
        players=["小月", "阿洛"],
        alive=["小月", "阿洛"],
        dead=[],
        frame_events=[],
    )

    assert "<svg" in svg
    assert "clip_player_0" in svg
    assert "小月" in svg
    assert "存活" in svg
    assert "<circle" in svg
    assert "scale(1.00)" not in svg


def test_day_events_are_split_into_speech_vote_and_relation_sections() -> None:
    events = [
        _event("E1", 1, "speech", "P1", content="先听发言"),
        _event("E2", 1, "vote", "P2", "P1", "P2 投给 P1"),
        _event("E3", 1, "death", target="P1", content="P1 出局"),
    ]

    speeches, votes, relations = split_phase_events(events)

    assert [event.event_id for event in speeches] == ["E1"]
    assert [event.event_id for event in votes] == ["E2"]
    assert [event.event_id for event in relations] == ["E3"]


def test_stage_table_uses_speech_capsules_and_vote_dots_without_vote_arrows() -> None:
    events = [
        _event("E1", 1, "speech", "P1", "P4", "我跳预言家，查杀 P4"),
        _event("E2", 1, "vote", "P2", "P4", "P2 投给 P4"),
    ]
    svg = generate_werewolf_circle_svg(
        players=["P1", "P2", "P4"],
        alive=["P1", "P2", "P4"],
        dead=[],
        frame_events=events,
        phase="day",
    )

    assert summarize_speech_event(events[0]) == "跳预言家"
    assert 'data-kind="speech-summary"' in svg
    assert "跳预言家" in svg
    assert 'data-kind="vote-dot"' in svg
    assert 'data-voter="P2"' in svg
    assert 'data-target="P4"' in svg
    assert ">2</text>" in svg
    assert "arr_vote" not in svg


def test_night_death_is_a_dimmed_status_not_an_arrow() -> None:
    death = _event("E9", 1, "death", target="P1", content="P1 夜间死亡")
    svg = generate_werewolf_circle_svg(
        players=["P1", "P2"],
        alive=["P2"],
        dead=["P1"],
        frame_events=[death],
        phase="night",
    )

    assert 'data-kind="death-state"' in svg
    assert "filter:grayscale(1)" in svg
    assert "夜死" in svg
    assert "arr_death" not in svg
    assert summarize_public_phase_results({"round": 1, "phase": "night"}, [death]) == "第一夜公开结果：P1 死亡"
