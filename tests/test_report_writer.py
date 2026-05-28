from wolflens.pipeline import WolfLensPipeline


def test_human_report_does_not_expose_raw_dicts() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    report = WolfLensPipeline().run(text, input_format="text", language="zh").human_report
    joined = "\n".join(report.overview + report.timeline + report.key_conflicts + report.conclusion)
    assert "{'alive_players'" not in joined
    assert '"alive_players"' not in joined
    assert "role_probabilities" not in joined
    assert report.belief_table
