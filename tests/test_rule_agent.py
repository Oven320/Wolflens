from wolflens.parser import GameParser
from wolflens.rule_agent import RuleAgent


def test_rule_agent_accepts_sample_with_warnings_only() -> None:
    text = open("examples/sample_game_6p.yaml", encoding="utf-8").read()
    config, events = GameParser().parse_yaml(text)
    result = RuleAgent().validate(config, events)
    assert result.ok
    assert events[0].event_id == "E1"
