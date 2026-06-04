from wolflens.parser import GameParser
from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import GameConfig, GameEvent


def test_text_parser_infers_rules_without_hardcoding_player_count() -> None:
    parsed = GameParser().parse_text_result(
        "6人自定义局，2狼人、1预言家、1守卫、2平民；屠城；有警长。"
        "第一天竞选警长时，P1 上警，P2 在警下听发言。"
    )

    assert parsed.config.win_condition == "kill_all"
    assert parsed.config.has_sheriff is True


def test_pipeline_no_sheriff_output_avoids_sheriff_only_terms() -> None:
    config = GameConfig(
        players=["P1", "P2", "P3", "P4", "P5", "P6"],
        roles={"werewolf": 2, "seer": 1, "guard": 1, "villager": 2},
        win_condition="kill_side",
        has_sheriff=False,
    )
    events = [
        GameEvent(event_id="E1", round_id=1, phase="speech", actor="P1", content="我跳预言家，查杀 P4。"),
        GameEvent(event_id="E2", round_id=1, phase="speech", actor="P4", content="我反跳预言家，P1 是狼。"),
        GameEvent(event_id="E3", round_id=1, phase="vote", actor="P2", target="P4", content="P2 投 P4。"),
    ]

    result = WolfLensPipeline().run_from_events(config, events)
    rendered = str(result.styled_outputs) + str(result.player_advices) + str(result.compact_report)

    assert "警徽流" not in rendered
    assert "警长归票" not in rendered
    assert "验人顺序" in rendered
    assert "屠边" in rendered


def test_pipeline_kill_all_output_mentions_total_count_tempo() -> None:
    config = GameConfig(
        players=["P1", "P2", "P3", "P4", "P5", "P6"],
        roles={"werewolf": 2, "seer": 1, "guard": 1, "villager": 2},
        win_condition="kill_all",
        has_sheriff=False,
    )
    events = [
        GameEvent(event_id="E1", round_id=1, phase="speech", actor="P1", content="先看票型。"),
        GameEvent(event_id="E2", round_id=1, phase="vote", actor="P2", target="P4", content="P2 投 P4。"),
    ]

    result = WolfLensPipeline().run_from_events(config, events)
    rendered = str(result.styled_outputs) + str(result.good_advice) + str(result.wolf_analysis)

    assert "屠城" in rendered
    assert "总人数" in rendered


def test_style_context_rephrases_player_conflict_labels() -> None:
    assert WolfLensPipeline._natural_conflict_label("P2 线") == "认 P2 的人"
    assert WolfLensPipeline._natural_conflict_label("P5 票线") == "投 P5 的人"
