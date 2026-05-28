from wolflens.pipeline import WolfLensPipeline


def test_pipeline_runs_without_api_key() -> None:
    text = open("examples/sample_game_6p.yaml", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="yaml")
    assert result.report.summary
    assert result.report.timeline
    assert result.counterfactuals
    assert "good_side" in result.report.strategic_advice
