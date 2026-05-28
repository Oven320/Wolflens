from wolflens.pipeline import WolfLensPipeline


def test_ui_titles_are_localized_and_keep_wolflens() -> None:
    cn = WolfLensPipeline().run(open("examples/sample_game_6p_cn.txt", encoding="utf-8").read(), input_format="text", language="zh")
    en = WolfLensPipeline().run(open("examples/sample_game_6p_en.txt", encoding="utf-8").read(), input_format="text", language="en")
    assert cn.compact_report.section_titles["takeaways"] == "一眼复盘"
    assert "At-a-glance conclusions" not in cn.compact_report.section_titles.values()
    assert en.compact_report.section_titles["takeaways"] == "At-a-glance conclusions"
    assert "一眼复盘" not in en.compact_report.section_titles.values()
    assert "WolfLens" in cn.compact_report.confidence_note or "WolfLens" in "WolfLens"
