from __future__ import annotations

import re
from difflib import SequenceMatcher

from wolflens.agent_harness import AgentHarness
from wolflens.agents.alignment_agent import StyleCritic
from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import EvidenceCard, GameConfig, GameEvent, GameState


def _normalized(text: str) -> str:
    text = re.sub(r"\bP\d+\b", "P", text)
    text = re.sub(r"\d+", "N", text)
    return re.sub(r"[，。；：、？！\s\"“”‘’'（）()《》<>]", "", text)


def test_personal_advice_is_not_name_swap_template() -> None:
    result = WolfLensPipeline().run(open("examples/sample_game_6p.yaml", encoding="utf-8").read(), input_format="yaml", language="zh")
    texts = [result.styled_outputs["players"][player]["natural_text"] for player in ("P1", "P2", "P3")]

    pairs = [
        SequenceMatcher(None, _normalized(left), _normalized(right)).ratio()
        for idx, left in enumerate(texts)
        for right in texts[idx + 1 :]
    ]

    assert max(pairs) < 0.72


def test_low_information_player_uses_observation_language() -> None:
    text = """
config:
  players: [P1, P2, P3, P4, P5, P6]
  roles: {werewolf: 2, seer: 1, witch: 1, villager: 2}
events:
  - event_id: E1
    round_id: 1
    phase: speech
    actor: P1
    content: 我是预言家，昨晚查杀 P4。
"""
    result = WolfLensPipeline().run(text, input_format="yaml", language="zh")
    p6 = result.styled_outputs["players"]["P6"]

    assert p6["focus_type"] == "low_information"
    assert "信息不足观察位" in p6["natural_text"]
    assert "站边太快" not in p6["natural_text"]


def test_non_low_information_advice_keeps_player_related_evidence() -> None:
    result = WolfLensPipeline().run(open("examples/sample_game_6p.yaml", encoding="utf-8").read(), input_format="yaml", language="zh")

    for player, item in result.styled_outputs["players"].items():
        if not re.fullmatch(r"P\d+", player):
            continue
        if item.get("focus_type") == "low_information":
            continue
        assert item.get("evidence_ids"), player
        assert item.get("player_context", {}).get("evidence_ids"), player


def test_dead_players_do_not_share_one_death_template(monkeypatch) -> None:
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    config = GameConfig(players=["P1", "P2", "P3"], roles={"seer": 1, "werewolf": 1, "villager": 1})
    events = [
        GameEvent(event_id="E1", round_id=1, phase="speech", actor="P1", content="P1 跳预言家，查杀 P3。"),
        GameEvent(event_id="E2", round_id=1, phase="vote", actor="P2", target="P3", content="P2 投票给 P3。"),
        GameEvent(event_id="E3", round_id=1, phase="death", target="P1", content="第一夜 P1 死亡。"),
        GameEvent(event_id="E4", round_id=1, phase="system", target="P2", content="第一天 P2 被放逐。"),
    ]
    state = GameState(alive_players=["P3"], dead_players=["P1", "P2"])
    evidence = {
        "EC-E1": EvidenceCard(
            evidence_id="EC-E1",
            source_event_id="E1",
            short_label="P1 跳预言家",
            source_text="P1 跳预言家，查杀 P3。",
            fact="P1 声称预言家并查杀 P3",
            interpretation="身份链需要复查",
            affected_players=["P1", "P3"],
        ),
        "EC-E2": EvidenceCard(
            evidence_id="EC-E2",
            source_event_id="E2",
            short_label="P2 投 P3",
            source_text="P2 投票给 P3。",
            fact="P2 投票给 P3",
            interpretation="P2 有明确落票动作",
            affected_players=["P2", "P3"],
        ),
    }
    styled = {"players": {"P1": {}, "P2": {}, "P3": {}}, "factions": {}, "recap": {}}

    output = AgentHarness().run(config=config, events=events, state=state, evidence_store=evidence, styled_outputs=styled)

    p1 = output.styled_outputs["players"]["P1"]
    p2 = output.styled_outputs["players"]["P2"]
    assert p1["focus_type"] == "identity_claim_conflict"
    assert p2["focus_type"] in {"public_result_exit", "speech_vote_gap", "late_follow_vote"}
    assert p1["natural_text"] != p2["natural_text"]


def test_style_critic_flags_semantic_duplicate_outputs() -> None:
    critic = StyleCritic()
    output = {
        "players": {
            "P1": {"natural_text": "P1 这轮要重点听。问题不是他投了谁，而是第一理由没讲清楚。", "evidence_ids": ["E1"], "focus_type": "speech_vote_gap", "player_context": {"vote_actions": ["v"]}},
            "P2": {"natural_text": "P2 这轮要重点听。问题不是他投了谁，而是第一理由没讲清楚。", "evidence_ids": ["E2"], "focus_type": "speech_vote_gap", "player_context": {"vote_actions": ["v"]}},
            "P3": {"natural_text": "P3 这轮要重点听。问题不是他投了谁，而是第一理由没讲清楚。", "evidence_ids": ["E3"], "focus_type": "speech_vote_gap", "player_context": {"vote_actions": ["v"]}},
        }
    }

    report = critic.evaluate(output, players={"P1", "P2", "P3"}, evidence_ids={"E1", "E2", "E3"})

    assert report["rewrite_needed"] is True
    assert report["semantic_duplicate"] is True
    assert report["repeated_opening"] is True
