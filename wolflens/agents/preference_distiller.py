from __future__ import annotations

from typing import Any

from wolflens.feedback_store import distill_preference_rule, save_feedback_with_optional_preference


class PreferenceDistiller:
    """Distill a user edit into an evidence-guarded preference reflection card.

    This module does not train model weights and does not treat user edits as
    game facts. It wraps the feedback_store rules so the agent boundary is
    explicit in docs and tests.
    """

    def distill(self, feedback_record: dict[str, Any]) -> dict[str, Any] | None:
        return distill_preference_rule(feedback_record)

    def save(self, feedback_record: dict[str, Any], path=None) -> tuple[dict[str, Any], dict[str, Any] | None]:
        if path is None:
            return save_feedback_with_optional_preference(feedback_record)
        return save_feedback_with_optional_preference(feedback_record, path)
