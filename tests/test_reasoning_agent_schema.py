from wolflens.agents.reasoning_agent import ReasoningAgent


def test_reasoning_agent_rejects_claim_without_valid_evidence() -> None:
    agent = ReasoningAgent()
    raw = {
        "player_claims": [
            {"player": "P2", "claim": "P2 需要复查", "evidence_ids": ["BAD"], "risk_level": "high"},
        ],
        "summary_claim": {"main_line": "P1/P4 对跳", "evidence_ids": ["EC-E1"]},
    }

    cleaned = agent.validate(raw, players={"P1", "P2"}, evidence_ids={"EC-E1"})

    assert cleaned is not None
    assert cleaned["player_claims"] == []
    assert cleaned["summary_claim"]["evidence_ids"] == ["EC-E1"]


def test_reasoning_agent_keeps_uncertainty_and_evidence_ids() -> None:
    agent = ReasoningAgent()
    raw = {
        "player_claims": [
            {
                "player": "P2",
                "claim": "P2 的推票理由需要复查",
                "evidence_ids": ["EC-E2"],
                "counter_evidence_ids": ["EC-E3"],
                "uncertainty": "medium",
                "risk_level": "medium",
                "suggested_questions": ["P2 为什么站这边？"],
            }
        ],
        "team_claims": [{"faction": "好人阵营", "claim": "先拆票型", "evidence_ids": ["EC-E2"], "uncertainty": "medium"}],
        "summary_claim": {"main_line": "P1/P4 对跳", "evidence_ids": ["EC-E2"], "uncertainty": "medium"},
    }

    cleaned = agent.validate(raw, players={"P1", "P2"}, evidence_ids={"EC-E2", "EC-E3"})

    assert cleaned["player_claims"][0]["player"] == "P2"
    assert cleaned["player_claims"][0]["evidence_ids"] == ["EC-E2"]
    assert cleaned["player_claims"][0]["counter_evidence_ids"] == ["EC-E3"]
    assert cleaned["player_claims"][0]["uncertainty"] == "medium"
