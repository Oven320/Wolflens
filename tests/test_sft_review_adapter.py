from wolflens.schema import GameConfig
from wolflens.sft_review_adapter import validate_review_answer


def _answer() -> dict:
    block = {"title": "标题", "phenomenon": "现象", "analysis": "分析", "advice": "建议", "evidence_refs": ["E1"]}
    return {
        "schema_version": "wolflens_sft_v0",
        "selected_player_advice": {"player_id": "P1", **block},
        "good_faction_advice": block,
        "wolf_faction_advice": block,
        "review_summary": block,
        "quality_flags": [],
    }


def test_review_answer_validator_accepts_complete_schema() -> None:
    config = GameConfig(players=["P1", "P2"], roles={"werewolf": 1, "villager": 1})

    assert validate_review_answer(_answer(), config) == []


def test_review_answer_validator_rejects_sheriff_terms_when_disabled() -> None:
    config = GameConfig(players=["P1", "P2"], roles={"werewolf": 1, "villager": 1}, has_sheriff=False)
    answer = _answer()
    answer["review_summary"] = {**answer["review_summary"], "advice": "下一轮再看警徽流。"}

    assert "无警长样本出现警长专属话术" in validate_review_answer(answer, config)
