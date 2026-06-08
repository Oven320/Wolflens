from __future__ import annotations

from typing import Any

from wolflens.feedback_store import retrieve_preference_rules


class PreferenceRetriever:
    """Retrieve ERPM cards for the current player context."""

    def retrieve(
        self,
        *,
        player_context: dict[str, Any],
        target_type: str = "personal_advice",
        limit: int = 3,
        path=None,
    ) -> list[dict[str, Any]]:
        focus_type = str(player_context.get("focus_type") or "")
        kwargs = {
            "target_type": target_type,
            "focus_type": focus_type,
            "limit": min(limit, 3),
        }
        if path is not None:
            kwargs["path"] = path
        return retrieve_preference_rules(**kwargs)
