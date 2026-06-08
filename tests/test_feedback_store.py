from pathlib import Path

from wolflens.feedback_store import (
    delete_preference_rule,
    distill_preference_rule,
    feedback_warnings,
    latest_revisions_for_game,
    list_feedback,
    list_preference_rules,
    make_feedback_record,
    retrieve_preference_rules,
    save_feedback,
    save_feedback_with_optional_preference,
    stable_game_id,
    summarize_feedback_preferences,
)
from wolflens.schema import GameConfig, GameEvent


def _game() -> tuple[GameConfig, list[GameEvent]]:
    config = GameConfig(players=["P1", "P2"], roles={"werewolf": 1, "villager": 1})
    events = [
        GameEvent(event_id="E1", round_id=1, phase="speech", actor="P1", content="P1 先表水。"),
        GameEvent(event_id="E2", round_id=1, phase="vote", actor="P2", target="P1", content="P2 投 P1。"),
    ]
    return config, events


def test_feedback_record_schema_is_traceable_without_full_raw_text(tmp_path: Path) -> None:
    config, events = _game()
    game_id = stable_game_id(config, events, raw_text="raw text should only be hashed")
    record = make_feedback_record(
        game_id=game_id,
        target_type="advice",
        target_id="advice:player:P2",
        original_text="P2 存在强推信号，建议追问其投票理由。",
        user_action="edit",
        user_revision="这轮先听2号把第一理由说清楚，别直接打死。",
        reason="更像狼人杀复盘话术",
        related_event_ids=["E2"],
        related_evidence_ids=["B-E2-1"],
        opt_in_memory=True,
    )

    assert record["game_id"] == game_id
    assert record["target_type"] == "advice"
    assert record["target_id"] == "advice:player:P2"
    assert record["user_action"] == "edit"
    assert record["related_event_ids"] == ["E2"]
    assert record["related_evidence_ids"] == ["B-E2-1"]
    assert "raw text should only be hashed" not in str(record)


def test_feedback_store_loads_latest_same_game_revision(tmp_path: Path) -> None:
    config, events = _game()
    game_id = stable_game_id(config, events)
    path = tmp_path / "feedback_store.json"

    save_feedback(
        make_feedback_record(
            game_id=game_id,
            target_type="advice",
            target_id="advice:player:P2",
            original_text="old",
            user_action="edit",
            user_revision="第一版改写",
            related_event_ids=["E2"],
            related_evidence_ids=["B-E2-1"],
            opt_in_memory=True,
        ),
        path,
    )
    save_feedback(
        make_feedback_record(
            game_id=game_id,
            target_type="advice",
            target_id="advice:player:P2",
            original_text="old",
            user_action="edit",
            user_revision="第二版改写",
            related_event_ids=["E2"],
            related_evidence_ids=["B-E2-1"],
            opt_in_memory=True,
        ),
        path,
    )

    assert latest_revisions_for_game(game_id, path)["advice:player:P2"] == "第二版改写"
    assert len(list_feedback(game_id=game_id, path=path)) == 2


def test_feedback_preferences_are_weak_style_hints_not_training(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    save_feedback(
        make_feedback_record(
            game_id="g1",
            target_type="claim",
            target_id="claim:recap",
            original_text="P2 很狼。",
            user_action="downscope",
            user_revision="",
            reason="不要定罪",
            related_event_ids=["E1"],
            related_evidence_ids=["B-E1-1"],
            apply_scope="future_all_reports",
            opt_in_memory=True,
        ),
        path,
    )

    hints = summarize_feedback_preferences(path)
    assert any("倾向性表达" in hint for hint in hints)
    assert not any("训练" in hint for hint in hints)


def test_no_opt_in_does_not_create_preference_rule(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    record = make_feedback_record(
        game_id="g1",
        target_type="personal_advice",
        target_id="advice:player:P2",
        original_text="old",
        user_action="edit",
        user_revision="先让他补第一理由。",
        related_event_ids=["E1"],
        related_evidence_ids=["EC-E1"],
        focus_type="speech_vote_gap",
        opt_in_memory=False,
    )

    save_feedback_with_optional_preference(record, path)

    assert list_preference_rules(path) == []


def test_opt_in_edit_distills_preference_rule(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    record = make_feedback_record(
        game_id="g1",
        target_type="personal_advice",
        target_id="advice:player:P2",
        original_text="old",
        user_action="edit",
        user_revision="别直接说他像狼，先问他为什么这票比另一个焦点位更急。",
        reason="太强硬",
        related_event_ids=["E1"],
        related_evidence_ids=["EC-E1"],
        focus_type="speech_vote_gap",
        apply_scope="future_similar_cases",
        opt_in_memory=True,
    )

    _, rule = save_feedback_with_optional_preference(record, path)

    assert rule is not None
    assert rule["scope"] == "personal_advice"
    assert rule["focus_type"] == "speech_vote_gap"
    assert "不能新增 evidence_id" in rule["evidence_constraints"]
    assert list_preference_rules(path)[0]["preference_id"] == rule["preference_id"]


def test_retrieve_preference_rules_is_capped_at_three(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    for idx in range(5):
        record = make_feedback_record(
            game_id=f"g{idx}",
            target_type="personal_advice",
            target_id=f"advice:player:P{idx}",
            original_text="old",
            user_action="edit",
            user_revision=f"先问第一理由，第{idx}条。",
            reason="太模板化",
            related_event_ids=["E1"],
            related_evidence_ids=["EC-E1"],
            focus_type="speech_vote_gap",
            opt_in_memory=True,
        )
        save_feedback_with_optional_preference(record, path)

    rules = retrieve_preference_rules(target_type="personal_advice", focus_type="speech_vote_gap", limit=10, path=path)

    assert len(rules) <= 3


def test_strong_unsupported_revision_gets_warning() -> None:
    warnings = feedback_warnings("P2 必狼，今天必出。", [])

    assert warnings
    assert "缺少证据" in warnings[0]


def test_delete_preference_rule(tmp_path: Path) -> None:
    path = tmp_path / "feedback_store.json"
    record = make_feedback_record(
        game_id="g1",
        target_type="personal_advice",
        target_id="advice:player:P2",
        original_text="old",
        user_action="edit",
        user_revision="先给追问，再给倾向。",
        related_event_ids=["E1"],
        related_evidence_ids=["EC-E1"],
        focus_type="speech_vote_gap",
        opt_in_memory=True,
    )
    _, rule = save_feedback_with_optional_preference(record, path)

    assert rule is not None
    assert delete_preference_rule(rule["preference_id"], path) is True
    assert list_preference_rules(path) == []
