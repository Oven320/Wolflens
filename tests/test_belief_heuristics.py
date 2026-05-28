from wolflens.pipeline import WolfLensPipeline


def test_cautious_player_is_not_highest_risk() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    risks = {row["玩家"]: row["风险等级"] for row in result.compact_report.player_risk_cards}
    assert risks["P5"] != "高"
    assert result.belief_state.beliefs["P5"].suspicion_score < result.belief_state.beliefs["P2"].suspicion_score


def test_pressure_and_claim_signals_are_distinct() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    signals = {(signal.player_id, signal.signal_type) for signal in result.speech_analysis.signals}
    assert ("P2", "strong_push") in signals
    assert ("P1", "seer_claim") in signals
    assert ("P1", "checked_wolf_claim") in signals
    assert ("P1", "strong_push") not in signals
    assert ("P5", "cautious_analysis") in signals
