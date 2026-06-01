import json

import pytest

from wolflens.memory_store import (
    get_player_memory,
    list_player_memories,
    load_game_records,
    save_game_record,
    update_player_memory,
)


def test_save_game_record_persists_summary_without_raw_text(tmp_path) -> None:
    store_path = tmp_path / "memory_store.json"

    save_game_record(
        game_id="game-001",
        raw_text_summary="Day 1 counterclaim review.",
        players=["Alice", "Bob"],
        phases=[{"phase_id": "day-1", "summary": "Alice challenged Bob's claim."}],
        key_claims=[
            {
                "claim": "Alice challenged Bob's claim.",
                "player_name": "Alice",
                "evidence_ids": ["event-001"],
                "visible_through_phase": "day-1",
            }
        ],
        store_path=store_path,
    )

    records = load_game_records(store_path)
    assert records[0]["raw_text_summary"] == "Day 1 counterclaim review."
    assert records[0]["key_claims"][0]["evidence_ids"] == ["event-001"]
    assert "raw_text" not in json.loads(store_path.read_text(encoding="utf-8"))["games"][0]


def test_update_player_memory_aggregates_exact_name_with_traceable_patterns(tmp_path) -> None:
    store_path = tmp_path / "memory_store.json"
    for game_id in ("game-001", "game-002"):
        save_game_record(game_id=game_id, players=["Alice", "alice"], store_path=store_path)

    update_player_memory(
        "Alice",
        game_id="game-001",
        style_summary="Often asks for claim clarification before voting.",
        observed_patterns=[{"pattern": "asks for claim clarification", "evidence_ids": ["event-001"]}],
        evidence_ids=["event-001"],
        visible_through_phase="day-1",
        store_path=store_path,
    )
    alice = update_player_memory(
        "Alice",
        game_id="game-002",
        style_summary="Repeatedly asks for claim clarification before voting.",
        observed_patterns=[{"pattern": "asks for claim clarification", "evidence_ids": ["event-020"]}],
        evidence_ids=["event-020"],
        visible_through_phase="day-2",
        store_path=store_path,
    )
    update_player_memory(
        "alice",
        game_id="game-002",
        evidence_ids=[],
        store_path=store_path,
    )

    assert alice["appearances"] == 2
    assert alice["game_ids"] == ["game-001", "game-002"]
    assert alice["observed_patterns"][0]["game_ids"] == ["game-001", "game-002"]
    assert alice["observed_patterns"][0]["evidence_ids"] == ["event-001", "event-020"]
    assert get_player_memory("Alice", store_path)["style_summary"].startswith("Repeatedly")
    assert get_player_memory("alice", store_path)["appearances"] == 1
    assert [item["player_name"] for item in list_player_memories(store_path)] == ["Alice", "alice"]


def test_observable_patterns_require_evidence_and_visible_phase(tmp_path) -> None:
    store_path = tmp_path / "memory_store.json"
    save_game_record(game_id="game-001", players=["Alice"], store_path=store_path)

    with pytest.raises(ValueError, match="evidence_ids"):
        update_player_memory(
            "Alice",
            game_id="game-001",
            observed_patterns=[{"pattern": "asks for clarification"}],
            visible_through_phase="day-1",
            store_path=store_path,
        )

    with pytest.raises(ValueError, match="visible_through_phase"):
        update_player_memory(
            "Alice",
            game_id="game-001",
            style_summary="Asks for clarification.",
            evidence_ids=["event-001"],
            store_path=store_path,
        )

    with pytest.raises(ValueError, match="visible_through_phase"):
        save_game_record(
            game_id="game-002",
            players=["Alice"],
            key_claims=[{"claim": "Alice asked for clarification.", "evidence_ids": ["event-002"]}],
            store_path=store_path,
        )

    with pytest.raises(ValueError, match="visibility_scope"):
        update_player_memory(
            "Alice",
            game_id="game-001",
            visibility_scope="future_events",
            store_path=store_path,
        )


def test_player_memory_update_requires_saved_game_and_player(tmp_path) -> None:
    store_path = tmp_path / "memory_store.json"
    save_game_record(game_id="game-001", players=["Alice"], store_path=store_path)

    with pytest.raises(ValueError, match="unknown game_id"):
        update_player_memory("Alice", game_id="game-002", store_path=store_path)

    with pytest.raises(ValueError, match="not recorded"):
        update_player_memory("Bob", game_id="game-001", store_path=store_path)
