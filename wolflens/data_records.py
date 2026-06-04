from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


WinCondition = Literal["kill_side", "kill_all"]
SourceType = Literal[
    "real_full_game",
    "real_transcript",
    "real_inspired_rewrite",
    "teacher_simulated_completion",
    "manual_test_case",
]
DatasetUse = Literal["reasoning_verification", "style_alignment", "legacy_sft_experiment"]


@dataclass(frozen=True)
class GameRecord:
    """Curated game facts, with public text separated from hidden truth."""

    record_type: Literal["GameRecord"]
    schema_version: str
    game_id: str
    title: str
    source_type: SourceType
    source_url: str
    source_title: str
    source_platform: str
    source_completeness: Literal["A0", "A1", "B", "C"]
    source_usage_note: str
    copyright_note: str
    board_config: str
    win_condition: WinCondition
    has_sheriff: bool
    players: list[str]
    phases: list[dict[str, Any]]
    public_text: str
    game_result: dict[str, Any]
    simulated_completion_fields: list[str] = field(default_factory=list)
    hidden_truth: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AnalysisRecord:
    """Human or teacher-model analysis for a GameRecord."""

    record_type: Literal["AnalysisRecord"]
    schema_version: str
    analysis_id: str
    game_id: str
    generator: Literal["human", "teacher_model", "rule_baseline"]
    selected_player: str
    selected_player_advice: dict[str, Any]
    good_faction_advice: dict[str, Any]
    wolf_faction_advice: dict[str, Any]
    review_summary: dict[str, Any]
    quality_flags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ExampleInput:
    """Public-only UI example. Must not contain answers or hidden truth."""

    record_type: Literal["ExampleInput"]
    schema_version: str
    example_id: str
    game_id: str
    title: str
    board_config: str
    win_condition: WinCondition
    has_sheriff: bool
    players: list[str]
    selected_player: str
    public_text: str
    source_type: SourceType
    source_usage_note: str


@dataclass(frozen=True)
class SFTExport:
    """Export metadata for JSONL generated from GameRecord + AnalysisRecord."""

    record_type: Literal["SFTExport"]
    schema_version: str
    export_id: str
    source_game_records: list[str]
    source_analysis_records: list[str]
    output_path: str
    dataset_use: DatasetUse
    notes: str
