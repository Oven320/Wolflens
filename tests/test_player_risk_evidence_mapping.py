from wolflens.pipeline import WolfLensPipeline


def test_player_risk_cards_keep_ids_but_show_natural_labels() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    p2 = next(row for row in result.compact_report.player_risk_cards if row["玩家"] == "P2")
    assert p2["evidence_ids"]
    assert "B-E" not in p2["主要原因"]
    labels = [result.evidence_store[eid].short_label for eid in p2["evidence_ids"] if eid in result.evidence_store]
    assert any("P2" in label for label in labels)
