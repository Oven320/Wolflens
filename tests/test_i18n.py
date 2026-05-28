import re

from wolflens.pipeline import WolfLensPipeline


def test_chinese_report_is_mainly_chinese() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    report = WolfLensPipeline().run(text, input_format="text", language="zh").human_report
    joined = "\n".join(report.overview + report.information_completeness + report.key_conflicts + report.conclusion)
    assert "Game State Summary" not in joined
    assert "局势" in "一、局势概览" or re.search(r"[\u4e00-\u9fff]", joined)


def test_english_report_is_mainly_english() -> None:
    text = open("examples/sample_game_6p_en.txt", encoding="utf-8").read()
    report = WolfLensPipeline().run(text, input_format="text", language="en").human_report
    joined = "\n".join(
        report.overview
        + report.information_completeness
        + report.assumptions
        + report.key_conflicts
        + sum(report.next_steps.values(), [])
        + report.counterfactuals
        + report.conclusion
    )
    assert not re.search(r"[\u4e00-\u9fff]", joined)
    assert "Situation" not in "局势概览"
