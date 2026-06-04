from wolflens.schema import GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import (
    StyleRealizer,
    humanize_faction_advice,
    humanize_player_advice,
    humanize_recap,
)


def test_seer_counterclaim_generates_table_talk() -> None:
    result = humanize_player_advice(
        PlayerAdvice(player_id="P2", current_position="P2 在双预言家对跳里强推 P1"),
        {"action_tags": ["跳预言家", "反跳", "查杀"], "stance": "偏 P4", "has_sheriff": True},
    )
    assert result["short_chain"]
    assert len(result["detail_steps"]) == 3
    assert "预言家对跳" in result["natural_text"]
    assert "警徽流" in result["copyable_script"]


def test_seer_counterclaim_avoids_sheriff_terms_when_disabled() -> None:
    result = humanize_player_advice(
        PlayerAdvice(player_id="P2", current_position="P2 在双预言家对跳里强推 P1"),
        {"action_tags": ["跳预言家", "反跳", "查杀"], "stance": "偏 P4", "has_sheriff": False},
    )
    joined = result["natural_text"] + result["copyable_script"]
    assert "警徽流" not in joined
    assert "验人顺序" in joined


def test_fast_vote_pressure_keeps_uncertainty_and_next_action() -> None:
    result = humanize_player_advice(
        PlayerAdvice(player_id="P3", current_position="P3 快速归票"),
        {"action_tags": ["强推", "归票", "带节奏"]},
    )
    assert "先别急着打死" in result["natural_text"]
    assert "抗推位" in result["natural_text"]
    assert "什么情况你会改票" in result["copyable_script"]
    assert result["plan"]["uncertainty"]


def test_good_player_under_pressure_gets_defense_space() -> None:
    result = humanize_player_advice(
        PlayerAdvice(player_id="P6", current_position="P6 发言少，被集中投票"),
        {"action_tags": ["表水", "抗推", "被集火", "发言少"]},
    )
    assert "表水" in result["natural_text"]
    assert "狼坑" in result["copyable_script"]
    assert "好人坑" in result["copyable_script"]


def test_special_role_terms_are_preserved() -> None:
    result = humanize_recap(
        "女巫报银水和毒口，守卫说昨晚守人，猎人准备开枪。",
        {"main_conflict": "神职信息"},
    )
    joined = result["natural_text"] + result["detail_steps"][1]["text"]
    assert "银水" in joined
    assert "毒口" in joined
    assert "守人" in joined
    assert "开枪" in joined


def test_faction_advice_supports_good_and_wolf_views() -> None:
    good = GoodSideAdvice(next_vote_suggestions=[{"player": "P2"}])
    wolf = WerewolfStrategyAnalysis()
    good_result = humanize_faction_advice(good, wolf, "good")
    wolf_result = humanize_faction_advice(good, wolf, "wolf")
    assert "先别急着把 P2 打死" in good_result["natural_text"]
    assert "归票" in good_result["natural_text"]
    assert "狼队" in wolf_result["natural_text"]
    assert wolf_result["copyable_script"]


def test_recap_uses_three_step_structure_and_avoids_report_tone() -> None:
    recap = humanize_recap("P1 跳预言家，P4 反跳。P2 强推归票。", {"target": "P2"})
    assert recap["short_chain"]
    assert [step["label"] for step in recap["detail_steps"]] == ["现象", "分析", "建议"]
    assert "先盘白天谁在带票" in recap["natural_text"]
    assert "风险较高" not in recap["natural_text"]
    assert recap["copyable_script"]


def test_pipeline_output_bundle_can_be_built_locally() -> None:
    realizer = StyleRealizer()
    bundle = realizer.build_outputs(
        {"P2": PlayerAdvice(player_id="P2", current_position="P2 强推 P1")},
        GoodSideAdvice(next_vote_suggestions=[{"player": "P2"}]),
        WerewolfStrategyAnalysis(),
        context={"main_conflict": "P1 vs P4 预言家对跳"},
        player_states=[{"player_id": "P2", "action_tags": ["强推", "投票"], "stance": "偏 P4"}],
    )
    assert bundle["players"]["P2"]["natural_text"]
    assert bundle["factions"]["good"]["copyable_script"]
    assert bundle["recap"]["detail_steps"]
