from __future__ import annotations

from pathlib import Path

from wolflens.agents.preference_distiller import PreferenceDistiller
from wolflens.agents.preference_effect_tracker import PreferenceEffectTracker
from wolflens.agents.preference_retriever import PreferenceRetriever
from wolflens.evaluation_metrics import diversity_score, evidence_preservation_rate, overfit_warning_count, preference_hit_rate, template_score
from wolflens.feedback_store import (
    delete_preference_rule,
    list_preference_rules,
    make_feedback_record,
    retrieve_preference_rules,
    save_feedback_with_optional_preference,
    set_preference_disabled,
)


def _record(idx: int = 1, *, opt_in: bool = True, focus: str = "speech_vote_gap") -> dict:
    return make_feedback_record(
        game_id=f"g{idx}",
        target_type="personal_advice",
        target_id=f"advice:player:P{idx}",
        player_id=f"P{idx}",
        original_text="现象：P2 有投票。分析：理由不足。建议：追问。",
        user_action="edit",
        user_revision="先别直接说他像狼，先问他为什么这票比另一个焦点位更急。",
        reason="太模板化",
        related_event_ids=["E1"],
        related_evidence_ids=["EC-E1"],
        focus_type=focus,
        opt_in_memory=opt_in,
    )


def test_opt_in_edit_creates_erpm_card_with_evidence_guard(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    _, card = save_feedback_with_optional_preference(_record(), path)

    assert card is not None
    assert card["card_id"].startswith("pref-")
    assert card["source_feedback_ids"]
    assert card["preference_rule"]["evidence_guard"]
    assert "不能新增 evidence_id" in card["preference_rule"]["evidence_guard"]


def test_preference_distiller_rule_fallback_creates_card() -> None:
    card = PreferenceDistiller().distill(_record())

    assert card is not None
    assert card["edit_delta"]["removed_patterns"]
    assert card["retrieval_keys"]


def test_retriever_caps_three_and_skips_disabled(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    cards = []
    for idx in range(5):
        _, card = save_feedback_with_optional_preference(_record(idx + 1), path)
        cards.append(card)
    set_preference_disabled(cards[0]["card_id"], True, path)

    found = PreferenceRetriever().retrieve(player_context={"focus_type": "speech_vote_gap"}, path=path)

    assert len(found) <= 3
    assert cards[0]["card_id"] not in {card["card_id"] for card in found}


def test_delete_erpm_card_removes_it_from_store(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    _, card = save_feedback_with_optional_preference(_record(), path)

    assert delete_preference_rule(card["card_id"], path) is True
    assert list_preference_rules(path) == []


def test_preference_effect_tracker_updates_strength(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    _, card = save_feedback_with_optional_preference(_record(), path)
    tracker = PreferenceEffectTracker()

    stronger = tracker.mark_success(card["card_id"], path)
    weaker = tracker.mark_failure(card["card_id"], path)

    assert stronger["success_count"] == 1
    assert weaker["failure_count"] == 1
    assert weaker["strength"] >= 1


def test_erpm_metrics_are_computable() -> None:
    texts = ["P1 现象：投票。分析：理由少。建议：追问。", "P2 先问投票理由，别直接打死。"]

    assert template_score(texts) > 0
    assert diversity_score(texts) >= 0
    assert evidence_preservation_rate({"P1": ["E1"]}, {"P1": ["E1", "E2"]}) == 1.0
    assert preference_hit_rate({"card_ids_used": ["pref-1"]}) == 1.0
    assert overfit_warning_count([{"semantic_duplicate": True}]) == 1
