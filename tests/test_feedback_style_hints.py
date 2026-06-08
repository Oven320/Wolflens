from wolflens.agent_harness import AgentHarness
from wolflens.feedback_store import make_feedback_record, save_feedback, summarize_feedback_preferences


def test_feedback_style_hints_are_limited_and_do_not_mention_training(tmp_path) -> None:
    path = tmp_path / "feedback_store.json"
    for idx in range(8):
        save_feedback(
            make_feedback_record(
                game_id=f"g{idx}",
                target_type="advice",
                target_id=f"advice:player:P{idx + 1}",
                original_text="P2 很狼。",
                user_action="edit",
                user_revision=f"先别打死，先让他补第一理由。第{idx}条",
                related_event_ids=["E1"],
                related_evidence_ids=["EC-E1"],
                apply_scope="future_all_reports",
                opt_in_memory=True,
            ),
            path,
        )

    hints = summarize_feedback_preferences(path)

    assert hints
    assert all("训练" not in hint for hint in hints)
    assert len(hints) <= 20


def test_agent_harness_style_hints_are_capped() -> None:
    harness = AgentHarness()

    hints = harness._style_hints([f"偏好 {idx}" for idx in range(10)], [])

    assert len(hints) == 5
