from wolflens.pipeline import WolfLensPipeline


def test_selected_player_candidates_are_authoritative_players_only() -> None:
    text = """
9人局。
P2在第1天补充表水：先表水自己的上一票，昨天投P4是因为他没有回应。
P4 第1天直接表水：我是平民，先问P2为什么跟票。
第二天 P6在第二天补充说我昨天投P3是因为他没给理由。
"""
    result = WolfLensPipeline().run(text, input_format="text", language="zh")

    assert result.config.players == [f"P{i}" for i in range(1, 10)]
    forbidden = {"第1天补充", "第1天直接表水", "第2天补充", "遗言", "投票时"}
    assert not forbidden & set(result.config.players)
    assert not forbidden & set(result.player_advices)
    assert not forbidden & set(result.styled_outputs["players"])
