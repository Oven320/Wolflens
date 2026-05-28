from wolflens.pipeline import WolfLensPipeline


def test_router_detects_claim_conflict_without_llm():
    text = "6人局，2狼1预言家1女巫2村民。P1跳预言家查杀P4，P4反跳预言家说P1是狼。P2强推P1。"

    result = WolfLensPipeline().run(text, input_format="text", language="zh")

    assert result.routing_decision is not None
    assert result.routing_decision.situation_type == "claim_conflict"
    assert "RoleLogicAnalyzer" in result.routing_decision.selected_analyzers
    assert result.routing_decision.requires_tom is True


def test_router_detects_focus_player_self_defense():
    text = "6人局。P2说今天必须出P4，P3也说P4像狼。P4说自己只是投票慢，不是划水。"

    result = WolfLensPipeline().run(text, input_format="text", language="zh", focus_player="P4")

    assert result.routing_decision.situation_type == "self_defense"
    assert "DefenseQualityAnalyzer" in result.routing_decision.selected_analyzers


def test_router_detects_witch_decision_when_potion_unknown():
    text = "6人局，2狼1预言家1女巫2村民。第二晚P1死亡，但不知道女巫是否用药。"

    result = WolfLensPipeline().run(text, input_format="text", language="zh")

    assert result.routing_decision.situation_type == "witch_decision"
    assert "NightActionAnalyzer" in result.routing_decision.selected_analyzers
    assert "missing_witch_usage" in result.routing_decision.missing_info_flags
