from wolflens.agent_harness import AgentHarness
from wolflens.schema import EvidenceCard, GameConfig, GameEvent, GameState


def _fixtures():
    config = GameConfig(players=["P1", "P2"], roles={"werewolf": 1, "villager": 1})
    events = [GameEvent(event_id="E1", round_id=1, phase="speech", actor="P2", content="P2 强推 P1。")]
    state = GameState(alive_players=["P1", "P2"])
    evidence_store = {
        "EC-E1": EvidenceCard(
            evidence_id="EC-E1",
            source_event_id="E1",
            short_label="P2 强推 P1",
            source_text="P2 强推 P1。",
            fact="P2 推 P1",
            interpretation="P2 推票理由需要复查",
            affected_players=["P1", "P2"],
        )
    }
    styled = {
        "players": {"P2": {"natural_text": "P2 要补理由。", "short_chain": ["投票", "理由少", "补逻辑"]}},
        "factions": {},
        "recap": {"natural_text": "先盘票型。"},
    }
    return config, events, state, evidence_store, styled


def test_agent_harness_without_key_uses_diverse_local_outputs(monkeypatch) -> None:
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    config, events, state, evidence_store, styled = _fixtures()

    output = AgentHarness().run(
        config=config,
        events=events,
        state=state,
        evidence_store=evidence_store,
        styled_outputs=styled,
    )

    assert output.trace["fallback_used"] is True
    assert output.trace["fallback_reason"] == "no_api_key"
    assert output.trace["reasoning_used"] is False
    assert output.trace["deepseek_called"] is False
    assert output.styled_outputs["players"]["P2"]["focus_type"] != ""
    assert "P2 要补理由" not in output.styled_outputs["players"]["P2"]["natural_text"]


class FakeReasoning:
    model = "fake-reasoning"

    class LLM:
        available = True
        last_call_info = {"called": True, "latency_ms": 11, "token_usage": {"total_tokens": 8}}

        def status(self):
            return {"model": "fake-model"}

    llm = LLM()

    def run(self, **kwargs):
        return {
            "player_claims": [{"player": "P2", "claim": "P2 需要复查", "evidence_ids": ["EC-E1"], "uncertainty": "medium"}],
            "team_claims": [],
            "summary_claim": {"main_line": "票型压力", "evidence_ids": ["EC-E1"], "uncertainty": "medium"},
            "warnings": [],
        }


class FakeAlignment:
    model = "fake-alignment"

    class LLM:
        available = True
        last_call_info = {"called": True, "latency_ms": 12, "token_usage": {"total_tokens": 10}}

        def status(self):
            return {"model": "fake-model", "provider": "fake"}

    llm = LLM()

    def run(self, **kwargs):
        styled = dict(kwargs["styled_outputs"])
        styled["players"] = dict(styled["players"])
        styled["players"]["P2"] = {**styled["players"]["P2"], "natural_text": "2号这轮先把第一理由补清楚。"}
        styled["_style_critic"] = {
            "human_style_score": 5,
            "template_score": 0,
            "repetition_score": 0,
            "evidence_grounded": True,
            "added_new_facts": False,
            "rewrite_needed": False,
            "issues": [],
        }
        return styled


def test_agent_harness_applies_valid_alignment_output(monkeypatch) -> None:
    monkeypatch.setenv("WOLFLENS_ENABLE_REASONING_AGENT", "1")
    config, events, state, evidence_store, styled = _fixtures()

    output = AgentHarness(FakeReasoning(), FakeAlignment()).run(
        config=config,
        events=events,
        state=state,
        evidence_store=evidence_store,
        styled_outputs=styled,
    )

    assert output.trace["reasoning_used"] is True
    assert output.trace["alignment_used"] is True
    assert output.trace["style_critic_used"] is True
    assert output.trace["deepseek_called"] is True
    assert "第一理由" in output.styled_outputs["players"]["P2"]["natural_text"]


def test_agent_harness_defaults_to_alignment_only_when_llm_available() -> None:
    config, events, state, evidence_store, styled = _fixtures()

    output = AgentHarness(FakeReasoning(), FakeAlignment()).run(
        config=config,
        events=events,
        state=state,
        evidence_store=evidence_store,
        styled_outputs=styled,
    )

    assert output.trace["reasoning_configured"] is False
    assert output.trace["reasoning_used"] is False
    assert output.trace["alignment_used"] is True
    assert output.trace["deepseek_called"] is True


def test_agent_harness_records_style_hints() -> None:
    config, events, state, evidence_store, styled = _fixtures()

    output = AgentHarness(FakeReasoning(), FakeAlignment()).run(
        config=config,
        events=events,
        state=state,
        evidence_store=evidence_store,
        styled_outputs=styled,
        style_hints=["不要写成定狼", "先给追问问题"],
    )

    assert output.trace["style_hints"] == ["不要写成定狼", "先给追问问题"]
