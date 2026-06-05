from wolflens.parser import GameParser
from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import GameConfig, GameEvent


def _config() -> GameConfig:
    return GameConfig(
        players=[f"P{i}" for i in range(1, 7)],
        roles={"werewolf": 2, "seer": 1, "witch": 1, "villager": 2},
    )


def test_run_from_events_does_not_fail_on_invalid_vote_actor() -> None:
    events = [
        GameEvent(event_id="E1", round_id=3, phase="vote", actor="昨天外置位", target="P2", content="昨天外置位投P2", public=True),
        GameEvent(event_id="E2", round_id=3, phase="vote", actor="P3", target="P2", content="P3投P2", public=True),
    ]

    result = WolfLensPipeline().run_from_events(_config(), events, language="zh")

    assert result.events[0].actor is None
    assert result.events[0].target == "P2"
    assert result.events[0].metadata["raw_actor"] == "昨天外置位"
    assert result.events[0].metadata["needs_review"] is True
    assert "昨天外置位" not in result.state.votes.get(3, {})
    assert result.compact_report.headline


def test_run_from_events_does_not_fail_on_invalid_vote_target() -> None:
    events = [
        GameEvent(event_id="E1", round_id=3, phase="vote", actor="P2", target="今天号", content="P2投今天号", public=True),
    ]

    result = WolfLensPipeline().run_from_events(_config(), events, language="zh")

    assert result.events[0].actor == "P2"
    assert result.events[0].target is None
    assert result.events[0].metadata["raw_target"] == "今天号"
    assert result.events[0].metadata["needs_review"] is True
    assert result.state.votes == {}


def test_run_from_events_does_not_treat_invalid_death_target_as_dead_player() -> None:
    events = [
        GameEvent(event_id="E1", round_id=3, phase="death", target="昨天外置位", content="昨天外置位出局", public=True),
    ]

    result = WolfLensPipeline().run_from_events(_config(), events, language="zh")

    assert result.events[0].target is None
    assert result.events[0].metadata["raw_target"] == "昨天外置位"
    assert result.events[0].metadata["needs_review"] is True
    assert result.state.dead_players == []
    assert result.compact_report.headline


def test_parse_and_pipeline_survive_bad_natural_language_fragments() -> None:
    text = "6人局。第三天 P3说昨天外置位别乱归票，抗推位先别打死，后面再把自己包装干净。"

    parsed = GameParser().parse_text_result(text)
    result = WolfLensPipeline().run(text, input_format="text", language="zh")

    assert parsed.events == [] or all(event.phase != "death" for event in parsed.events)
    assert result.compact_report.headline
    assert "分析失败" not in result.compact_report.headline


def test_valid_public_exile_still_updates_dead_player_after_sanitizing() -> None:
    events = [
        GameEvent(event_id="E1", round_id=3, phase="death", target="P2", content="第三天公开结果：P2 4 票，P5 1 票，P2 被放逐。", public=True),
    ]

    result = WolfLensPipeline().run_from_events(_config(), events, language="zh")

    assert result.events[0].target == "P2"
    assert result.state.dead_players == ["P2"]
