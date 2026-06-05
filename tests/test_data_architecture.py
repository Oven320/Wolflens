import json

from tools.verify_data_architecture import EXAMPLES_DIR, SFT_EXPORTS_DIR, validate_all
from tools.verify_full_game_records import run as verify_full_games
from wolflens.example_inputs import EXAMPLES_HUMAN_STYLE_V1_DIR, EXAMPLES_SIMULATED_V1_DIR, load_example_inputs


def test_data_architecture_boundaries_are_valid() -> None:
    stats = validate_all()

    assert stats["game_records"] >= 5
    assert stats["examples"] >= 5
    assert SFT_EXPORTS_DIR.exists()


def test_ui_examples_are_public_only() -> None:
    examples, source = load_example_inputs()

    assert len(examples) >= 5
    assert str(EXAMPLES_HUMAN_STYLE_V1_DIR) in source
    for path in EXAMPLES_HUMAN_STYLE_V1_DIR.glob("*.json"):
        if path.name == "example_cursor.json":
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert "hidden_truth" not in payload
        assert "assistant_answer" not in payload
        assert "messages" not in payload


def test_ui_examples_do_not_use_sft_exports() -> None:
    _, source = load_example_inputs()

    assert "data\\sft" not in source
    assert "data/sft" not in source


def test_full_game_records_are_valid_and_preferred_for_ui_examples() -> None:
    result = verify_full_games(
        "data/games_simulated_v1",
        "data/examples_simulated_v1",
        require_balanced_winners=True,
    )

    assert result["games"] == 10
    assert result["winner_counts"]["good"] == 5
    assert result["winner_counts"]["wolf"] == 5
    assert all(item["reached_game_end"] for item in result["stats"])
    assert all(item["speech_order_valid"] for item in result["stats"])
    assert all(item["speech_causality_valid"] for item in result["stats"])
    assert all(item["simulated_speech_ratio"] <= 0.4 for item in result["stats"])

    examples, source = load_example_inputs()
    assert len(examples) >= 10
    assert "data\\examples_human_style_v1" in source or "data/examples_human_style_v1" in source
