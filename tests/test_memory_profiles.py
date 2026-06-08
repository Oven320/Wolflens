from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from wolflens.memory_store import (
    DuplicateMemoryError,
    delete_game_memory,
    list_player_profiles,
    list_saved_games,
    load_game_memory,
    rebuild_player_profiles,
    save_current_game_memory,
)
from wolflens.schema import GameConfig, GameEvent


def _result(selected_player: str = "P1") -> SimpleNamespace:
    return SimpleNamespace(
        compact_report={
            "headline": "P1 白天主动追问票型理由。",
            "key_takeaways": ["P1 追问 P2 的站边理由。"],
            "top_evidence": [{"evidence_id": "E1", "fact": "P1 追问 P2"}],
            "confidence_note": "本地规则复盘。",
        },
        detailed_report={"full_timeline": ["D1 speech"]},
        human_report={},
        report={"summary": "summary"},
        styled_outputs={},
        player_advices={
            selected_player: {
                "avoid_sentence": "别只说我觉得。",
                "strategies": [{"action": "补清第一理由"}],
            }
        },
        good_advice={"information_gain_actions": [{"action": "追问第一理由"}]},
        wolf_analysis={"wolf_strategy_options": [{"action": "顺着公开分歧打散票型"}]},
    )


def _config() -> GameConfig:
    return GameConfig(players=["P1", "P2"], roles={"werewolf": 1, "villager": 1}, has_sheriff=True)


def _events(game_no: int = 1) -> list[GameEvent]:
    return [
        GameEvent(
            event_id=f"E{game_no}-1",
            round_id=1,
            phase="speech",
            actor="P1",
            target="P2",
            content="P1 强推并追问 P2 为什么站边，还要求解释票型。",
        ),
        GameEvent(
            event_id=f"E{game_no}-2",
            round_id=1,
            phase="vote",
            actor="P1",
            target="P2",
            content="P1 跟主票型投 P2。",
        ),
    ]


def _counterclaim_discussion_events() -> list[GameEvent]:
    return [
        GameEvent(
            event_id="E-discuss-1",
            round_id=1,
            phase="speech",
            actor="P1",
            target=None,
            content="P1 说 P2 和 P7 对跳预言家，自己先观望，投票前再看警徽流。",
        ),
        GameEvent(
            event_id="E-discuss-2",
            round_id=1,
            phase="speech",
            actor="P2",
            target=None,
            content="P2 跳预言家，给 P6 查杀。",
        ),
        GameEvent(
            event_id="E-discuss-3",
            round_id=1,
            phase="speech",
            actor="P7",
            target=None,
            content="P7 跳预言家，给 P3 金水。",
        ),
    ]


def test_empty_memory_library_returns_empty_lists(tmp_path: Path) -> None:
    assert list_saved_games(tmp_path / "memory") == []
    assert list_player_profiles(tmp_path / "memory") == []


def test_save_duplicate_delete_and_rebuild_profiles(tmp_path: Path) -> None:
    memory_dir = tmp_path / "memory"

    saved = save_current_game_memory(
        raw_input_text="game text",
        config=_config(),
        events=_events(1),
        result=_result(),
        selected_player="P1",
        title="第一局",
        memory_dir=memory_dir,
    )
    game_id = saved["game"]["game_id"]
    assert list_saved_games(memory_dir)[0]["game_id"] == game_id
    assert load_game_memory(game_id, memory_dir)["selected_player_advice"]

    try:
        save_current_game_memory(
            raw_input_text="game text",
            config=_config(),
            events=_events(1),
            result=_result(),
            selected_player="P1",
            title="第一局",
            memory_dir=memory_dir,
        )
    except DuplicateMemoryError as exc:
        assert exc.existing_game_id == game_id
    else:
        raise AssertionError("duplicate save should not silently append")

    profiles = list_player_profiles(memory_dir)
    assert [profile["player_name"] for profile in profiles] == ["P1", "P2"]
    assert profiles[0]["sample_warning"] == "样本较少，画像只作参考。"

    delete_game_memory(game_id, memory_dir)
    assert list_saved_games(memory_dir) == []
    assert list_player_profiles(memory_dir) == []


def test_same_name_players_merge_across_games(tmp_path: Path) -> None:
    memory_dir = tmp_path / "memory"

    for idx in range(3):
        save_current_game_memory(
            raw_input_text=f"game text {idx}",
            config=_config(),
            events=_events(idx),
            result=_result(),
            selected_player="P1",
            title=f"第 {idx} 局",
            memory_dir=memory_dir,
        )

    profiles = {profile["player_name"]: profile for profile in list_player_profiles(memory_dir)}
    assert profiles["P1"]["appearance_count"] == 3
    assert profiles["P1"]["sample_warning"] == ""
    assert "强势" in " ".join(profiles["P1"]["speech_style"])
    assert "跟主票型" in profiles["P1"]["voting_style"]

    first_game = list_saved_games(memory_dir)[0]["game_id"]
    delete_game_memory(first_game, memory_dir)
    profiles = {profile["player_name"]: profile for profile in list_player_profiles(memory_dir)}
    assert profiles["P1"]["appearance_count"] == 2
    assert profiles["P1"]["sample_warning"] == "样本较少，画像只作参考。"


def test_discussing_counterclaims_does_not_mark_player_as_seer_claimant(tmp_path: Path) -> None:
    memory_dir = tmp_path / "memory"
    config = GameConfig(players=["P1", "P2", "P7"], roles={"werewolf": 1, "seer": 1, "villager": 1}, has_sheriff=True)

    saved = save_current_game_memory(
        raw_input_text="P1 discusses P2/P7 counterclaim.",
        config=config,
        events=_counterclaim_discussion_events(),
        result=_result(),
        selected_player="P1",
        memory_dir=memory_dir,
    )["game"]
    profiles = {profile["player_name"]: profile for profile in list_player_profiles(memory_dir)}

    assert "跳预言家" not in profiles["P1"]["common_actions"]
    assert "跳预言家" in profiles["P2"]["common_actions"]
    assert "跳预言家" in profiles["P7"]["common_actions"]
    assert "P1" not in saved["one_line_summary"].split("对跳预言家")[0]


def test_saved_game_contains_required_advice_fields(tmp_path: Path) -> None:
    memory_dir = tmp_path / "memory"
    saved = save_current_game_memory(
        raw_input_text="game text",
        config=_config(),
        events=_events(1),
        result=_result(),
        selected_player="P1",
        memory_dir=memory_dir,
    )["game"]

    for key in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"):
        assert saved[key], key


def test_memory_profiles_do_not_feed_pipeline_identity_logic() -> None:
    pipeline_source = Path("wolflens/pipeline.py").read_text(encoding="utf-8")
    assert "memory_store" not in pipeline_source
    assert "player_memory_profile" not in pipeline_source
