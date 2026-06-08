from __future__ import annotations

from wolflens.feedback_store import update_preference_effect


class PreferenceEffectTracker:
    """Track whether an injected preference remained useful after user action."""

    def mark_success(self, preference_id: str, path=None) -> dict | None:
        if path is None:
            return update_preference_effect(preference_id, success=True)
        return update_preference_effect(preference_id, success=True, path=path)

    def mark_failure(self, preference_id: str, path=None) -> dict | None:
        if path is None:
            return update_preference_effect(preference_id, success=False)
        return update_preference_effect(preference_id, success=False, path=path)
