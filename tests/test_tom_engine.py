from wolflens.schema import CandidateStrategy, GameState
from wolflens.tom_engine import ToMEngine


def test_default_mind_states_are_mixed_and_overridable():
    engine = ToMEngine()

    states = engine.build_default_mind_states(["P1", "P2", "P3", "P4"], {"P2": 3})

    levels = [state.reasoning_level for state in states.values()]
    assert states["P2"].reasoning_level == 3
    assert len(set(levels)) > 1


def test_tom_evaluation_returns_rankable_risk_benefit_fields():
    engine = ToMEngine()
    states = engine.build_default_mind_states(["P1", "P2", "P3"])
    action = CandidateStrategy(
        action="暂不站死边，要求双方给出证据",
        intended_goal="降低误站边风险",
        benefit="更容易被逻辑型玩家接受",
        risk="可能被新手玩家误解为拖票",
        speech_template="我先看证据和验人逻辑，再决定投谁。",
        suitable_when="信息不足",
        not_suitable_when="必须立即归票",
    )

    evaluation = engine.evaluate_candidate_action(
        action,
        GameState(alive_players=["P1", "P2", "P3"]),
        states,
    )

    assert evaluation.persuasion_score > 0
    assert evaluation.misunderstanding_risk > 0
    assert evaluation.recommended_adjustment
    assert evaluation.expected_interpretations
