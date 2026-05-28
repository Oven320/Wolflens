from __future__ import annotations

from collections import Counter

from .schema import GameEvent, GameState, MissingInfoReport, RoutingDecision, SpeechAnalysis


class SituationRouter:
    """Task-aware router that selects analysis modules from the current replay state."""

    def route(
        self,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        missing: MissingInfoReport,
        focus_player: str | None = None,
    ) -> RoutingDecision:
        text = "\n".join(event.content for event in events)
        signal_types = {signal.signal_type for signal in speech.signals}
        missing_codes = [item.code for item in missing.items]

        situation = "generic_review"
        confidence = 0.55
        reason = "未识别到高特异局面，使用通用复盘分析。"
        requires_counterfactual = False

        if self._has_endgame(state):
            situation, confidence, reason = "endgame", 0.78, "存活人数较少，进入残局轮次判断。"
            requires_counterfactual = True
        elif self._has_night_dead_seer(state, events):
            situation, confidence, reason = "night_death_seer", 0.82, "疑似预言家或跳身份玩家夜间死亡。"
            requires_counterfactual = True
        elif any(token in text for token in ["女巫", "救", "毒", "用药", "药"]):
            situation, confidence, reason = "witch_decision", 0.76, "女巫用药或用药未知会影响夜死解释。"
            requires_counterfactual = True
        elif self._has_claim_conflict(state):
            situation, confidence, reason = "claim_conflict", 0.86, "场上存在身份对跳或预言家对跳。"
            requires_counterfactual = True
        elif "checked_wolf_claim" in signal_types or "查杀" in text:
            situation, confidence, reason = "checked_player_defense", 0.8, "存在查杀声明，被查杀牌需要表水。"
            requires_counterfactual = True
        elif focus_player and self._is_focus_under_pressure(focus_player, events, state):
            situation, confidence, reason = "self_defense", 0.78, f"{focus_player} 正在被投票或发言集火。"
        elif self._has_vote_pressure(state, text):
            situation, confidence, reason = "vote_pressure", 0.74, "投票分裂或平票风险明显。"
            requires_counterfactual = True
        elif any(token in text for token in ["互保", "互踩", "保", "踩", "狼坑"]):
            situation, confidence, reason = "team_relation", 0.68, "文本中出现互保互踩或狼坑关系。"
        elif any(event.phase == "speech" for event in events):
            situation, confidence, reason = "speech_review", 0.62, "主要信息来自单轮或多轮发言。"

        analyzers = self._analyzers_for(situation)
        if missing_codes:
            analyzers.append("MissingInfoAgent")
        if requires_counterfactual:
            analyzers.append("CounterfactualSimulator")
        if "ToMEvaluatorAgent" not in analyzers:
            analyzers.append("ToMEvaluatorAgent")

        return RoutingDecision(
            situation_type=situation,
            confidence=confidence,
            selected_analyzers=list(dict.fromkeys(analyzers)),
            requires_tom=True,
            requires_counterfactual=requires_counterfactual,
            missing_info_flags=missing_codes,
            reason=reason,
        )

    def _analyzers_for(self, situation: str) -> list[str]:
        base = ["SpeechSignalAgent", "EvidenceBuilder", "BeliefTrackerAgent"]
        mapping = {
            "claim_conflict": base + ["RoleLogicAnalyzer", "VotePatternAnalyzer"],
            "checked_player_defense": base + ["RoleLogicAnalyzer", "DefenseQualityAnalyzer"],
            "self_defense": base + ["DefenseQualityAnalyzer", "VotePatternAnalyzer"],
            "vote_pressure": base + ["VotePatternAnalyzer"],
            "witch_decision": base + ["RoleLogicAnalyzer", "NightActionAnalyzer"],
            "night_death_seer": base + ["RoleLogicAnalyzer", "NightActionAnalyzer"],
            "speech_review": base + ["SpeechReviewAnalyzer"],
            "team_relation": base + ["TeamRelationAnalyzer"],
            "endgame": base + ["VotePatternAnalyzer", "EndgameAnalyzer"],
            "generic_review": base + ["NeutralReviewer"],
        }
        return mapping.get(situation, mapping["generic_review"])

    def _has_claim_conflict(self, state: GameState) -> bool:
        role_to_players: dict[str, list[str]] = {}
        for player, roles in state.claims.items():
            for role in roles:
                role_to_players.setdefault(role, []).append(player)
        return any(len(players) > 1 for players in role_to_players.values())

    def _has_vote_pressure(self, state: GameState, text: str) -> bool:
        if any(token in text for token in ["平票", "分票", "归票", "PK"]):
            return True
        for votes in state.votes.values():
            counts = Counter(votes.values())
            if len(counts) >= 2 and counts.most_common()[0][1] == counts.most_common()[1][1]:
                return True
        return False

    def _has_night_dead_seer(self, state: GameState, events: list[GameEvent]) -> bool:
        seer_claimers = {player for player, roles in state.claims.items() if "seer" in roles}
        for event in events:
            target = event.target or event.actor
            if event.phase == "death" and target in seer_claimers and (event.round_id > 1 or "夜" in event.content or "night" in event.content.lower()):
                return True
        return False

    def _is_focus_under_pressure(self, focus_player: str, events: list[GameEvent], state: GameState) -> bool:
        votes_against = sum(1 for votes in state.votes.values() for target in votes.values() if target == focus_player)
        speech_pressure = any(
            focus_player in event.content and any(token in event.content for token in ["必须投", "必须出", "强推", "今天出"])
            for event in events
        )
        return votes_against >= 2 or speech_pressure

    def _has_endgame(self, state: GameState) -> bool:
        return 0 < len(state.alive_players) <= 3
