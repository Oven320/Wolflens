from wolflens.pipeline import WolfLensPipeline


def test_compact_report_is_short_and_evidence_backed() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    compact = result.compact_report
    joined = "\n".join(compact.key_takeaways)
    assert compact.section_titles["takeaways"] == "一眼复盘"
    assert len(compact.key_takeaways) <= 5
    assert "{" not in joined
    assert "role_probabilities" not in joined
    assert any(item.get("evidence_id") for item in compact.top_evidence)
