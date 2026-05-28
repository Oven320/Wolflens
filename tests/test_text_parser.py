from wolflens.parser import GameParser


def test_cn_natural_language_sample_parses_players_and_key_events() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = GameParser().parse_text_result(text)
    assert result.config.players == ["P1", "P2", "P3", "P4", "P5", "P6"]
    assert result.config.roles["werewolf"] == 2
    assert any(event.phase == "speech" and event.actor == "P1" for event in result.events)
    assert any(event.phase == "vote" and event.actor == "P2" and event.target == "P1" for event in result.events)
    assert any(event.phase == "death" and event.target == "P4" for event in result.events)


def test_en_natural_language_sample_parses_counterclaim() -> None:
    text = open("examples/sample_game_6p_en.txt", encoding="utf-8").read()
    result = GameParser().parse_text_result(text)
    assert result.config.players[:2] == ["P1", "P2"]
    assert any(event.phase == "speech" and event.actor == "P4" for event in result.events)
    assert any(event.phase == "death" and event.target == "P1" for event in result.events)
