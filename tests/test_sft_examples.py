import json

from app import _format_role_config, _is_standard_role_config_text, _parse_role_config
from wolflens.ui_components import get_board_default_roles
from wolflens.example_inputs import get_next_example_index, load_example_inputs
from wolflens import example_inputs


def test_load_example_input_keeps_rules_and_players(tmp_path) -> None:
    sample = {
        "record_type": "ExampleInput",
        "schema_version": "wolflens_data_v1",
        "example_id": "example_demo",
        "game_id": "case_demo",
        "title": "demo",
        "selected_player": "P2",
        "board_config": "3人自定义局；屠城；无警长",
        "win_condition": "kill_all",
        "has_sheriff": False,
        "players": ["P1", "P2", "P3"],
        "public_text": "第零夜平安夜。第一天 P1 发言。",
        "source_type": "manual_test_case",
        "source_usage_note": "test",
    }
    path = tmp_path / "example.json"
    path.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

    examples, source = load_example_inputs((path,))
    example = examples[0]

    assert example["game_text"].startswith("第零夜平安夜")
    assert example["players"] == ["P1", "P2", "P3"]
    assert example["selected_player"] == "P2"
    assert example["win_condition"] == "kill_all"
    assert example["has_sheriff"] is False
    assert source == str(path)


def test_example_cursor_cycles_without_hardcoded_total() -> None:
    assert get_next_example_index(3, 0) == (0, 1)
    assert get_next_example_index(3, 2) == (2, 0)
    assert get_next_example_index(7, 9) == (2, 3)


def test_load_example_inputs_falls_back_after_broken_preferred_file(tmp_path) -> None:
    broken = tmp_path / "broken.json"
    healthy = tmp_path / "healthy.jsonl"
    broken.write_text("{broken", encoding="utf-8")
    healthy.write_text(
        json.dumps(
            {
                "record_type": "ExampleInput",
                "schema_version": "wolflens_data_v1",
                "example_id": "example_healthy",
                "game_id": "game_healthy",
                "title": "healthy",
                "board_config": "2人测试",
                "win_condition": "kill_side",
                "has_sheriff": False,
                "players": ["P1", "P2"],
                "selected_player": "P1",
                "public_text": "第一天 P1 发言。",
                "source_type": "manual_test_case",
                "source_usage_note": "test",
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    examples, source = load_example_inputs((broken, healthy))

    assert len(examples) == 1
    assert source == str(healthy)


def test_load_example_inputs_deduplicates_player_variants(tmp_path) -> None:
    path = tmp_path / "variants.json"
    common = {
        "record_type": "ExampleInput",
        "schema_version": "wolflens_data_v1",
        "game_id": "game_variants",
        "title": "variants",
        "board_config": "2人测试",
        "win_condition": "kill_side",
        "has_sheriff": False,
        "players": ["P1", "P2"],
        "public_text": "第一天 P1 发言。",
        "source_type": "manual_test_case",
        "source_usage_note": "test",
    }
    path.write_text(
        json.dumps(
            [
                {**common, "example_id": "example_1", "selected_player": "P1"},
                {**common, "example_id": "example_2", "selected_player": "P2"},
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    examples, _ = load_example_inputs((path,))

    assert len(examples) == 1


def test_default_examples_read_data_examples_only() -> None:
    examples, source = load_example_inputs()

    assert examples
    assert "data\\examples" in source or "data/examples" in source
    assert "data\\sft" not in source and "data/sft" not in source
    assert all("assistant_answer" not in example for example in examples)


def test_custom_example_role_config_counts_implicit_single_roles() -> None:
    roles = _parse_role_config("6人自定义局：预言家、守卫、2狼人、2平民；屠边；有警长")

    assert sum(roles.values()) == 6
    assert roles["guard"] == 1


def test_custom_role_config_counts_compact_chinese_roles() -> None:
    roles = _parse_role_config("预言家、女巫、猎人、3狼人、3平民")

    assert sum(roles.values()) == 9
    assert roles["seer"] == 1
    assert roles["witch"] == 1
    assert roles["hunter"] == 1
    assert roles["werewolf"] == 3
    assert roles["villager"] == 3


def test_standard_role_config_text_can_be_cleared_when_switching_custom() -> None:
    assert _is_standard_role_config_text(_format_role_config(get_board_default_roles("6")))
    assert not _is_standard_role_config_text("预言家、女巫、猎人、3狼人、3平民")
