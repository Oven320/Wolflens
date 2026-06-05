from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = ROOT / "data" / "examples"
EXAMPLES_SIMULATED_V1_DIR = ROOT / "data" / "examples_simulated_v1"
EXAMPLES_GOLD_V1_DIR = ROOT / "data" / "examples_gold_v1"
EXAMPLES_FULL_DIR = ROOT / "data" / "examples_full"
EXAMPLES_FULL_V2_DIR = ROOT / "data" / "examples_full_v2"
EXAMPLES_HUMAN_STYLE_V1_DIR = ROOT / "data" / "examples_human_style_v1"
CURSOR_PATH = EXAMPLES_SIMULATED_V1_DIR / "example_cursor.json"


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def _read_example_file(path: Path) -> list[dict[str, Any]]:
    if path.suffix == ".jsonl":
        return _read_jsonl(path)
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    return payload if isinstance(payload, list) else [payload]


def _clean_example(row: dict[str, Any]) -> dict[str, Any] | None:
    forbidden = {"messages", "assistant", "assistant_answer", "hidden_truth", "hidden_truth_for_dataset_construction"}
    if forbidden.intersection(row):
        return None
    if row.get("record_type") != "ExampleInput":
        return None
    public_text = str(row.get("public_text", "")).strip()
    if not public_text:
        return None
    players = [str(player) for player in row.get("players", [])]
    return {
        "game_text": public_text,
        "game_id": str(row.get("game_id", "")),
        "example_id": str(row.get("example_id", "")),
        "title": str(row.get("title", "")),
        "board_config": str(row.get("board_config", "")),
        "win_condition": str(row.get("win_condition", "kill_side")),
        "has_sheriff": bool(row.get("has_sheriff", False)),
        "selected_player": str(row.get("selected_player", "")),
        "players": players,
        "source_type": str(row.get("source_type", "")),
        "source_usage_note": str(row.get("source_usage_note", "")),
    }


def load_example_inputs(paths: tuple[Path, ...] | None = None) -> tuple[list[dict[str, Any]], str]:
    """Load public-only UI examples, preferring human-style examples over older test examples."""

    if paths is not None:
        return _load_from_paths(paths)
    for folder in (
        EXAMPLES_HUMAN_STYLE_V1_DIR,
        EXAMPLES_SIMULATED_V1_DIR,
        EXAMPLES_GOLD_V1_DIR,
        EXAMPLES_FULL_V2_DIR,
        EXAMPLES_FULL_DIR,
    ):
        full = tuple(sorted(folder.glob("*.json")) + sorted(folder.glob("*.jsonl")))
        examples, source = _load_from_paths(full)
        if examples:
            return examples, source
    fallback = tuple(sorted(EXAMPLES_DIR.glob("*.json")) + sorted(EXAMPLES_DIR.glob("*.jsonl")))
    return _load_from_paths(fallback)


def _load_from_paths(candidates: tuple[Path, ...]) -> tuple[list[dict[str, Any]], str]:
    examples: list[dict[str, Any]] = []
    sources: list[str] = []
    for path in candidates:
        if path.name == CURSOR_PATH.name or not path.exists():
            continue
        try:
            for row in _read_example_file(path):
                if isinstance(row, dict):
                    example = _clean_example(row)
                    if example:
                        examples.append(example)
                        sources.append(str(path))
        except (OSError, TypeError, ValueError, json.JSONDecodeError):
            continue
    deduped = list({example["game_text"]: example for example in reversed(examples)}.values())[::-1]
    return deduped, ", ".join(dict.fromkeys(sources))


def load_example_cursor(path: Path = CURSOR_PATH) -> int:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        return max(0, int(payload.get("next_index", 0)))
    except (OSError, TypeError, ValueError, json.JSONDecodeError):
        return 0


def save_example_cursor(next_index: int, path: Path = CURSOR_PATH) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"next_index": max(0, int(next_index))}, ensure_ascii=False) + "\n", encoding="utf-8")
    except OSError:
        pass


def get_next_example_index(total: int, cursor: int | None = None) -> tuple[int, int]:
    if total <= 0:
        raise ValueError("total must be positive")
    current = load_example_cursor() if cursor is None else max(0, int(cursor))
    index = current % total
    return index, (index + 1) % total
