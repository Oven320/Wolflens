from __future__ import annotations

from wolflens.example_inputs import (
    CURSOR_PATH,
    EXAMPLES_DIR,
    EXAMPLES_SIMULATED_V1_DIR,
    EXAMPLES_GOLD_V1_DIR,
    EXAMPLES_FULL_DIR,
    EXAMPLES_FULL_V2_DIR,
    get_next_example_index,
    load_example_cursor,
    load_example_inputs,
    save_example_cursor,
)


EXAMPLE_PATHS = tuple(
    sorted(EXAMPLES_SIMULATED_V1_DIR.glob("*.json"))
    + sorted(EXAMPLES_SIMULATED_V1_DIR.glob("*.jsonl"))
    + sorted(EXAMPLES_GOLD_V1_DIR.glob("*.json"))
    + sorted(EXAMPLES_GOLD_V1_DIR.glob("*.jsonl"))
    + sorted(EXAMPLES_FULL_V2_DIR.glob("*.json"))
    + sorted(EXAMPLES_FULL_V2_DIR.glob("*.jsonl"))
    + sorted(EXAMPLES_FULL_DIR.glob("*.json"))
    + sorted(EXAMPLES_FULL_DIR.glob("*.jsonl"))
    + sorted(EXAMPLES_DIR.glob("*.json"))
    + sorted(EXAMPLES_DIR.glob("*.jsonl"))
)


def load_sft_examples(paths=None):
    """Backward-compatible wrapper. UI examples now come only from data/examples."""

    return load_example_inputs(paths)


def extract_input_from_sft_sample(sample):
    """Compatibility shim for older tests; SFT rows are no longer a UI source."""

    return {
        "game_text": sample.get("public_text", ""),
        "game_id": sample.get("game_id", ""),
        "board_config": sample.get("board_config", ""),
        "win_condition": sample.get("win_condition", "kill_side"),
        "has_sheriff": bool(sample.get("has_sheriff", False)),
        "selected_player": sample.get("selected_player", ""),
        "players": sample.get("players", []),
    }
