from wolflens.schema import GameState, RoutingDecision
from wolflens.strategy_generator import CandidateStrategyGenerator


def test_strategy_generator_uses_situation_specific_moves():
    route = RoutingDecision(
        situation_type="checked_player_defense",
        confidence=0.8,
        selected_analyzers=["DefenseQualityAnalyzer"],
        requires_tom=True,
        requires_counterfactual=True,
        reason="存在查杀声明。",
    )

    strategies = CandidateStrategyGenerator().generate(
        route,
        GameState(alive_players=["P1", "P2", "P3"]),
        focus_player="P3",
    )

    combined = "\n".join(item.action + item.speech_template for item in strategies)
    assert "表水" in combined
    assert "验人逻辑" in combined
