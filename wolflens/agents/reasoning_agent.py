from __future__ import annotations

import json
import os
from typing import Any

from wolflens.llm_client import LLMClient
from wolflens.schema import EvidenceCard, GameConfig, GameEvent, GameState


class ReasoningAgent:
    """Evidence-constrained optional LLM reviewer.

    The agent only receives structured events and evidence summaries. It does
    not receive raw logs or hidden roles, and invalid JSON is rejected.
    """

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.model = os.getenv("WOLFLENS_REASONING_MODEL") or os.getenv("WOLFLENS_LLM_MODEL") or "deepseek-v4-flash"

    def run(
        self,
        *,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        evidence_store: dict[str, EvidenceCard],
        player_contexts: dict[str, dict[str, Any]] | None = None,
        language: str = "zh",
    ) -> dict[str, Any] | None:
        if not self.llm.available:
            return None
        evidence_ids = set(evidence_store)
        players = set(config.players)
        system = (
            "You are the Reasoning Agent for WolfLens, a fictional Werewolf replay reviewer. "
            "Use only the provided visible structured events and evidence summaries. "
            "Do not infer hidden roles, do not use future/raw text, and do not make definitive accusations. "
            "For each important player, identify the single most review-worthy line in this phase: "
            "whether their speech and vote connect, whether they pushed too fast, followed votes without a reason, "
            "left fallback space, changed sides, looked like a possible bus/cover play, or needs one concrete follow-up question. "
            "Prefer player-specific claims over generic statements like 'there is pressure in the room'. "
            "Return JSON only with keys: player_claims, team_claims, summary_claim, warnings. "
            "Every claim must include evidence_ids and uncertainty."
        )
        payload = {
            "language": language,
            "players": config.players,
            "state": {
                "alive_players": state.alive_players,
                "dead_players": state.dead_players,
                "claims": state.claims,
                "votes": state.votes,
            },
            "events": [
                {
                    "event_id": event.event_id,
                    "round_id": event.round_id,
                    "phase": event.phase,
                    "actor": event.actor,
                    "target": event.target,
                    "content": event.content[:240],
                    "public": event.public,
                }
                for event in events
                if event.public
            ],
            "evidence": [
                {
                    "evidence_id": card.evidence_id,
                    "source_event_id": card.source_event_id,
                    "short_label": card.short_label,
                    "fact": card.fact,
                    "interpretation": card.interpretation,
                    "affected_players": card.affected_players,
                    "uncertainty": card.uncertainty,
                }
                for card in evidence_store.values()
            ],
            "review_focus": [
                "player_main_contradiction",
                "speech_vote_link",
                "push_or_follow_reason",
                "side_switch_or_wavering",
                "night_result_recheck",
                "best_next_question",
                "counter_evidence",
            ],
            "player_contexts": player_contexts or {},
            "focus_type_policy": {
                "allowed": [
                    "vote_inconsistency",
                    "late_follow_vote",
                    "identity_claim_conflict",
                    "pressure_response",
                    "night_death_info",
                    "counter_push",
                    "low_information",
                    "wolf_team_link",
                    "good_side_coordination",
                    "speech_vote_gap",
                    "public_result_exit",
                    "generic_review",
                ],
                "rule": "Do not assign the same focus_type to more than two players unless their evidence is genuinely the same. If a player has little evidence, use low_information instead of inventing a push/side-taking claim.",
            },
        }
        raw = self.llm.chat_json_configured(
            system,
            json.dumps(payload, ensure_ascii=False),
            model=self.model,
            temperature=0.2,
            timeout=45,
            thinking=True,
            reasoning_effort="high",
        )
        if not raw:
            return None
        return self.validate(raw, players=players, evidence_ids=evidence_ids)

    def validate(self, raw: dict[str, Any], *, players: set[str], evidence_ids: set[str]) -> dict[str, Any] | None:
        try:
            player_claims = [self._clean_player_claim(item, players, evidence_ids) for item in raw.get("player_claims", [])]
            player_claims = [item for item in player_claims if item]
            team_claims = [self._clean_team_claim(item, evidence_ids) for item in raw.get("team_claims", [])]
            team_claims = [item for item in team_claims if item]
            summary_claim = self._clean_summary_claim(raw.get("summary_claim") or {}, evidence_ids)
            warnings = [str(item)[:180] for item in raw.get("warnings", []) if str(item).strip()]
        except Exception:
            return None
        return {
            "player_claims": player_claims,
            "team_claims": team_claims,
            "summary_claim": summary_claim,
            "warnings": warnings,
        }

    def _clean_player_claim(self, item: Any, players: set[str], evidence_ids: set[str]) -> dict[str, Any] | None:
        if not isinstance(item, dict):
            return None
        player = str(item.get("player") or "").strip()
        if player not in players:
            return None
        evidence = self._filter_ids(item.get("evidence_ids", []), evidence_ids)
        if not evidence:
            return None
        uncertainty = self._one_of(item.get("uncertainty"), {"low", "medium", "high"}, "medium")
        risk = self._one_of(item.get("risk_level"), {"low", "medium", "elevated", "high"}, "medium")
        return {
            "player": player,
            "focus_type": str(item.get("focus_type") or "generic_review")[:48],
            "claim": str(item.get("claim") or "")[:240],
            "evidence_ids": evidence,
            "counter_evidence_ids": self._filter_ids(item.get("counter_evidence_ids", []), evidence_ids),
            "uncertainty": uncertainty,
            "risk_level": risk,
            "suggested_questions": [str(q)[:120] for q in item.get("suggested_questions", [])[:3] if str(q).strip()],
        }

    def _clean_team_claim(self, item: Any, evidence_ids: set[str]) -> dict[str, Any] | None:
        if not isinstance(item, dict):
            return None
        evidence = self._filter_ids(item.get("evidence_ids", []), evidence_ids)
        if not evidence:
            return None
        return {
            "faction": str(item.get("faction") or "")[:40],
            "claim": str(item.get("claim") or "")[:260],
            "evidence_ids": evidence,
            "uncertainty": self._one_of(item.get("uncertainty"), {"low", "medium", "high"}, "medium"),
        }

    def _clean_summary_claim(self, item: Any, evidence_ids: set[str]) -> dict[str, Any]:
        if not isinstance(item, dict):
            item = {}
        return {
            "main_line": str(item.get("main_line") or "")[:280],
            "evidence_ids": self._filter_ids(item.get("evidence_ids", []), evidence_ids),
            "uncertainty": self._one_of(item.get("uncertainty"), {"low", "medium", "high"}, "medium"),
        }

    def _filter_ids(self, values: Any, allowed: set[str]) -> list[str]:
        if isinstance(values, str):
            values = [values]
        if not isinstance(values, list):
            return []
        return list(dict.fromkeys(str(value) for value in values if str(value) in allowed))[:8]

    def _one_of(self, value: Any, allowed: set[str], default: str) -> str:
        text = str(value or "").strip().lower()
        return text if text in allowed else default
