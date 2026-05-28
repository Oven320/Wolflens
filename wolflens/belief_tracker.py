from __future__ import annotations

from collections import Counter

from .schema import BeliefState, Evidence, GameConfig, GameEvent, GameState, PlayerBelief, SpeechAnalysis


class BeliefTrackerAgent:
    """Heuristic role/suspicion estimator with evidence-backed score changes."""

    wolf_roles = {"werewolf", "wolf", "minion", "assassin", "evil"}

    def estimate(
        self,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
    ) -> BeliefState:
        base_probs = self._base_role_distribution(config)
        beliefs = {
            player: PlayerBelief(
                player_id=player,
                role_probabilities=dict(base_probs),
                suspicion_score=0.5,
                trust_score=0.5,
                evidence=[],
            )
            for player in config.players
        }

        for signal in speech.signals:
            belief = beliefs.get(signal.player_id)
            if not belief:
                continue
            if signal.signal_type in {"counterclaim", "contradiction", "perspective_slip", "over-defense"}:
                self._adjust(
                    belief,
                    event_id=signal.event_id,
                    text=f"{signal.evidence_id}: {signal.description}",
                    suspicion_delta=0.08 * signal.confidence,
                    trust_delta=-0.05 * signal.confidence,
                    weight=signal.confidence,
                )
            elif signal.signal_type == "strong_push":
                self._adjust(
                    belief,
                    event_id=signal.event_id,
                    text=f"{signal.evidence_id}: {signal.description}",
                    suspicion_delta=0.075 * signal.confidence,
                    trust_delta=-0.045 * signal.confidence,
                    weight=signal.confidence,
                )
            elif signal.signal_type in {"claim", "seer_claim", "checked_wolf_claim"}:
                self._adjust(
                    belief,
                    event_id=signal.event_id,
                    text=f"{signal.evidence_id}: {signal.description}",
                    suspicion_delta=0.01 * signal.confidence,
                    trust_delta=0.005 * signal.confidence,
                    weight=signal.confidence,
                )
            elif signal.signal_type == "cautious_analysis":
                self._adjust(
                    belief,
                    event_id=signal.event_id,
                    text=f"{signal.evidence_id}: {signal.description}",
                    suspicion_delta=-0.035 * signal.confidence,
                    trust_delta=0.05 * signal.confidence,
                    weight=signal.confidence,
                )

        vote_counts_by_round = {round_id: Counter(votes.values()) for round_id, votes in state.votes.items()}
        for idx, event in enumerate(events):
            if event.phase == "vote" and event.actor and event.target:
                round_counts = vote_counts_by_round.get(event.round_id, Counter())
                if round_counts[event.target] >= 2:
                    has_claim_context = event.target in state.claims or any(
                        event.target in ev.content and ("查杀" in ev.content or "wolf" in ev.content.lower())
                        for ev in events
                        if ev.phase == "speech"
                    )
                    suspicion_delta = 0.02 if has_claim_context else 0.05
                    trust_delta = -0.01 if has_claim_context else -0.03
                    self._adjust(
                        beliefs[event.actor],
                        event_id=event.event_id,
                        text=f"{event.event_id}: {event.actor} 跟随多人投向 {event.target}，存在抱团/冲票信号。",
                        suspicion_delta=suspicion_delta,
                        trust_delta=trust_delta,
                        weight=0.6,
                    )
            if event.phase == "death":
                target = event.target or event.actor
                if target in beliefs:
                    self._adjust(
                        beliefs[target],
                        event_id=event.event_id,
                        text=f"{event.event_id}: {target} 已出局，公共视角下其继续操纵投票的风险下降。",
                        suspicion_delta=-0.08,
                        trust_delta=0.06,
                        weight=0.4,
                    )
                    is_night_death = event.round_id > 1 or any(token in event.content.lower() for token in ["夜", "night", "died at night"])
                    if target in state.claims and is_night_death:
                        for prior in events[:idx]:
                            if prior.phase == "speech" and prior.actor and target in prior.content and prior.actor in beliefs:
                                self._adjust(
                                    beliefs[prior.actor],
                                    event_id=event.event_id,
                                    text=f"{event.event_id}: {target} 夜死/出局后，早前围绕 {target} 的强推或淡化发言需要复查。",
                                    suspicion_delta=0.035,
                                    trust_delta=-0.015,
                                    weight=0.45,
                                )

        self._apply_claim_role_probs(config, state, beliefs)
        for belief in beliefs.values():
            belief.suspicion_score = round(min(1.0, max(0.0, belief.suspicion_score)), 3)
            belief.trust_score = round(min(1.0, max(0.0, belief.trust_score)), 3)
            belief.role_probabilities = self._normalize(belief.role_probabilities)
            belief.suspicion_level = self._level(belief.suspicion_score)
            belief.trust_level = self._level(belief.trust_score)
            belief.confidence_level = self._confidence_level(belief)

        notes = ["Beliefs are heuristic and explainable, not strict Bayesian posterior probabilities."]
        if config.mode == "player_view":
            notes.append("player_view mode: hidden_roles are ignored by belief and strategy agents.")
        return BeliefState(beliefs=beliefs, notes=notes)

    def _base_role_distribution(self, config: GameConfig) -> dict[str, float]:
        total_roles = sum(config.roles.values()) or len(config.players) or 1
        return {role: count / total_roles for role, count in config.roles.items()}

    def _adjust(
        self,
        belief: PlayerBelief,
        event_id: str,
        text: str,
        suspicion_delta: float,
        trust_delta: float,
        weight: float,
    ) -> None:
        belief.suspicion_score += suspicion_delta
        belief.trust_score += trust_delta
        belief.evidence.append(
            Evidence(
                evidence_id=f"B-{event_id}-{len(belief.evidence) + 1}",
                event_id=event_id,
                text=text,
                weight=round(weight, 3),
            )
        )

    def _apply_claim_role_probs(
        self,
        config: GameConfig,
        state: GameState,
        beliefs: dict[str, PlayerBelief],
    ) -> None:
        claimers_by_role: dict[str, list[str]] = {}
        for player, roles in state.claims.items():
            for role in roles:
                claimers_by_role.setdefault(role, []).append(player)
        for role, claimers in claimers_by_role.items():
            for player in claimers:
                if player not in beliefs or role not in beliefs[player].role_probabilities:
                    continue
                if len(claimers) == 1:
                    beliefs[player].role_probabilities[role] += 0.18
                    beliefs[player].trust_score += 0.04
                else:
                    beliefs[player].role_probabilities[role] += 0.09
                    beliefs[player].suspicion_score += 0.07

    def _normalize(self, probs: dict[str, float]) -> dict[str, float]:
        clipped = {role: max(0.0, value) for role, value in probs.items()}
        total = sum(clipped.values()) or 1.0
        return {role: round(value / total, 3) for role, value in clipped.items()}

    def _level(self, score: float) -> str:
        if score >= 0.66:
            return "high"
        if score >= 0.45:
            return "medium"
        return "low"

    def _confidence_level(self, belief: PlayerBelief) -> str:
        if len(belief.evidence) >= 3:
            return "high"
        if belief.evidence:
            return "medium"
        return "low"
