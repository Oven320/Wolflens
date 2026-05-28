from wolflens.pipeline import WolfLensPipeline


def test_counterfactual_uses_actual_elimination_direction() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    scenario = result.counterfactuals[0].scenario
    assert "P1" in scenario or "延后" in scenario
    assert "转向 P4" not in scenario
    assert "而不是 P4" in scenario or "延后" in scenario
