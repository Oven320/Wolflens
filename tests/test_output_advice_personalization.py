import json

from wolflens.pipeline import WolfLensPipeline


def test_output_cards_vary_by_player_and_use_analysis_labels() -> None:
    text = open("examples/sample_game_6p.yaml", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="yaml", language="zh")

    p1 = result.styled_outputs["players"]["P1"]
    p3 = result.styled_outputs["players"]["P3"]
    wolf = result.styled_outputs["factions"]["wolf"]
    recap = result.styled_outputs["recap"]

    assert p1["short_chain"] != p3["short_chain"]
    assert "预言家" in " ".join(p1["short_chain"])
    assert "投票" in " ".join(p3["short_chain"])
    assert wolf["perspective"] == "wolf"
    assert "狼队" in wolf["natural_text"]
    for card in (p1, p3, wolf, recap):
        assert [step["label"] for step in card["detail_steps"]] == ["现象", "分析", "建议"]
    assert "原因：" not in json.dumps(result.styled_outputs, ensure_ascii=False)


def test_low_information_player_gets_dedicated_advice() -> None:
    text = """
config:
  players: [P1, P2, P3, P4, P5, P6]
  roles: {werewolf: 2, seer: 1, witch: 1, villager: 2}
events:
  - event_id: E1
    round_id: 1
    phase: speech
    actor: P1
    content: 我是预言家，昨晚查杀 P4。
"""
    result = WolfLensPipeline().run(text, input_format="yaml", language="zh")

    p6 = result.styled_outputs["players"]["P6"]
    assert "发言/行动信息不足" in " ".join(p6["short_chain"])


def test_three_selected_players_never_share_the_same_personal_advice() -> None:
    text = open("examples/sample_game_6p.yaml", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="yaml", language="zh")

    rendered = {
        player: " ".join(result.styled_outputs["players"][player]["short_chain"])
        for player in ("P1", "P3", "P6")
    }

    assert len(set(rendered.values())) == 3
    for player, advice in rendered.items():
        assert player in advice
