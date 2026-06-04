from __future__ import annotations

import re

from .player_state import compute_player_state_by_phase
from .schema import GameConfig, GameEvent, GameState


class StateTracker:
    """Maintain public replay state from public events."""

    claim_patterns = {
        "seer": [r"我是预言家", r"跳预言家", r"反跳", r"claim(?:s|ed)?\s+seer", r"counterclaim(?:s|ed)?\s+seer", r"i am seer"],
        "werewolf": [r"我是狼", r"claim(?:s)?\s+wolf"],
        "guard": [r"我是守卫", r"claim(?:s|ed)?\s+guard"],
        "witch": [r"我是女巫", r"claim(?:s|ed)?\s+witch"],
        "villager": [r"我是平民", r"claim(?:s|ed)?\s+villager"],
    }

    def track(self, config: GameConfig, events: list[GameEvent]) -> GameState:
        claims: dict[str, list[str]] = {player: [] for player in config.players}
        votes: dict[int, dict[str, str]] = {}
        timeline: list[str] = []
        event_index = {event.event_id: event for event in events}

        for event in events:
            timeline.append(self._timeline_line(event))
            if event.phase == "speech" and event.actor:
                for role, patterns in self.claim_patterns.items():
                    if role == "seer" and any(token in event.content for token in ["没有反跳", "不反跳", "未反跳"]):
                        continue
                    if any(re.search(pattern, event.content, re.I) for pattern in patterns):
                        if role not in claims.setdefault(event.actor, []):
                            claims[event.actor].append(role)
            elif event.phase == "vote" and event.actor and event.target:
                votes.setdefault(event.round_id, {})[event.actor] = event.target
        player_state = compute_player_state_by_phase(events, config.players)

        return GameState(
            alive_players=player_state["alive_players"],
            dead_players=player_state["dead_players"],
            claims={k: v for k, v in claims.items() if v},
            votes=votes,
            deaths=list(player_state["death_records"].values()),
            timeline=timeline,
            event_index=event_index,
        )

    def _timeline_line(self, event: GameEvent) -> str:
        actor = f"{event.actor} " if event.actor else ""
        target = f" -> {event.target}" if event.target else ""
        content = f": {event.content}" if event.content else ""
        return f"[{event.event_id}] R{event.round_id} {event.phase}: {actor}{target}{content}"
