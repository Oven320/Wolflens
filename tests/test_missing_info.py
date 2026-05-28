from wolflens.missing_info import MissingInfoAgent
from wolflens.parser import GameParser
from wolflens.pipeline import WolfLensPipeline


def test_missing_info_detects_non_blocking_gaps() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    parsed = GameParser().parse_text_result(text)
    report = MissingInfoAgent().inspect(parsed)
    codes = {item.code for item in report.items}
    assert "missing_final_roles" in codes
    assert "missing_tie_rule" in codes
    assert not report.blocking


def test_pipeline_continues_with_missing_information() -> None:
    text = "6人局，2狼1预言家1女巫2村民。P1跳预言家说查杀P4。"
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    assert result.human_report
    assert result.missing_info
    assert result.human_report.assumptions
