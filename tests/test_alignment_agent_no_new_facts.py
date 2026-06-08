from wolflens.agents.alignment_agent import AlignmentAgent, StyleCritic


def _styled_outputs():
    return {
        "players": {
            "P2": {
                "natural_text": "P2 这轮要补票型理由。",
                "copyable_script": "P2 你说一下为什么投这里。",
                "short_chain": ["P2 已投票", "理由还不清楚", "补第一理由"],
                "detail_steps": [
                    {"label": "现象", "text": "P2 已投票"},
                    {"label": "分析", "text": "理由还不清楚"},
                    {"label": "建议", "text": "补第一理由"},
                ],
            }
        },
        "factions": {},
        "recap": {"natural_text": "先盘票型。"},
    }


def test_alignment_agent_ignores_unknown_players_and_unknown_evidence() -> None:
    agent = AlignmentAgent()
    raw = {
        "players": {
            "P2": {
                "natural_text": "2号先别被直接打死，重点让他说清楚第一票为什么落这里。",
                "evidence_ids": ["EC-E2", "FAKE-EVIDENCE"],
            },
            "P9": {"natural_text": "新增玩家不应该出现", "evidence_ids": ["EC-E2"]},
        },
        "warnings": [],
    }

    patched = agent.validate_and_apply(raw, _styled_outputs(), players={"P1", "P2"}, evidence_ids={"EC-E2"})

    assert "P9" not in patched["players"]
    assert patched["players"]["P2"]["evidence_ids"] == ["EC-E2"]
    assert "第一票" in patched["players"]["P2"]["natural_text"]


def test_alignment_agent_preserves_existing_outputs_when_payload_invalid() -> None:
    agent = AlignmentAgent()
    styled = _styled_outputs()

    patched = agent.validate_and_apply({"players": {"P2": "not object"}}, styled, players={"P2"}, evidence_ids={"EC-E2"})

    assert patched["players"]["P2"]["natural_text"] == styled["players"]["P2"]["natural_text"]


def test_alignment_preference_does_not_change_evidence_or_risk_level() -> None:
    agent = AlignmentAgent()
    styled = _styled_outputs()
    styled["players"]["P2"]["evidence_ids"] = ["EC-E2"]
    styled["players"]["P2"]["risk_level"] = "medium"
    raw = {
        "players": {
            "P2": {
                "natural_text": "2号先补第一理由，别直接写成定狼。",
                "evidence_ids": ["FAKE"],
                "risk_level": "high",
            }
        }
    }

    patched = agent.validate_and_apply(raw, styled, players={"P2"}, evidence_ids={"EC-E2"})

    assert patched["players"]["P2"]["evidence_ids"] == ["EC-E2"]
    assert patched["players"]["P2"]["risk_level"] == "medium"


def test_style_critic_flags_template_output_for_rewrite() -> None:
    critic = StyleCritic()
    output = {
        "players": {
            "P2": {
                "natural_text": "现象：P2 投票。分析：理由不足。建议：追问他。",
                "evidence_ids": ["EC-E2"],
            }
        }
    }

    report = critic.evaluate(output, players={"P2"}, evidence_ids={"EC-E2"})

    assert report["rewrite_needed"] is True
    assert report["template_score"] > 0


def test_style_critic_rejects_added_players_and_evidence() -> None:
    critic = StyleCritic()
    output = {
        "players": {
            "P2": {
                "natural_text": "P9 也很可疑。",
                "evidence_ids": ["FAKE"],
            }
        }
    }

    report = critic.evaluate(output, players={"P2"}, evidence_ids={"EC-E2"})

    assert report["added_new_facts"] is True
    assert report["evidence_grounded"] is False


def test_alignment_agent_loads_human_style_examples() -> None:
    agent = AlignmentAgent()

    examples = agent._style_examples_text()

    assert "人类复盘" in examples
    assert "现象 / 分析 / 建议" in examples
