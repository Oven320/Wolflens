from __future__ import annotations

import re

from .schema import CandidateStrategy, GameEvent, GameState, PlayerMindState, ToMEvaluation


class ToMEngine:
    """Rule-based Theory-of-Mind evaluator for social deduction replay strategy."""

    DEFAULT_LEVELS = [1, 2, 1, 0, 2, 3]

    def build_default_mind_states(
        self,
        players: list[str],
        level_overrides: dict[str, int] | None = None,
        events: list[GameEvent] | None = None,
    ) -> dict[str, PlayerMindState]:
        level_overrides = level_overrides or {}
        inferred = self._infer_levels(players, events or [])
        states: dict[str, PlayerMindState] = {}
        for idx, player in enumerate(players):
            level = int(level_overrides.get(player, inferred.get(player, self.DEFAULT_LEVELS[idx % len(self.DEFAULT_LEVELS)])))
            states[player] = PlayerMindState(
                player_id=player,
                reasoning_level=max(0, min(3, level)),
                aggression=round(0.35 + 0.15 * (idx % 4), 2),
                risk_tolerance=round(0.4 + 0.1 * ((idx + 1) % 4), 2),
                social_influence=round(0.45 + 0.1 * (idx % 3), 2),
                notes=[self._level_note(level)],
            )
        return states

    def _infer_levels(self, players: list[str], events: list[GameEvent]) -> dict[str, int]:
        levels: dict[str, int] = {}
        for player in players:
            texts = " ".join(event.content for event in events if event.actor == player)
            if any(token in texts for token in ["倒钩", "做身份", "反套路"]):
                levels[player] = 3
            elif any(token in texts for token in ["票型", "收益", "互保", "互踩", "警徽流"]):
                levels[player] = 2
            elif any(token in texts for token in ["因为", "理由", "逻辑", "查杀"]):
                levels[player] = 1
            elif any(token in texts for token in ["强推", "必须投", "跟票", "都行"]):
                levels[player] = 0
        return levels

    def update_mind_states_from_events(
        self,
        states: dict[str, PlayerMindState],
        state: GameState,
        events: list[GameEvent],
    ) -> dict[str, PlayerMindState]:
        for mind in states.values():
            for player in states:
                if player != mind.player_id:
                    mind.trust_scores.setdefault(player, 0.5)
                    mind.suspicion_scores.setdefault(player, 0.5)

        for event in events:
            actor = event.actor
            mentioned = self._mentioned_players(event.content)
            if event.phase == "speech" and actor in states:
                if any(token in event.content for token in ["强推", "必须投", "查杀"]):
                    states[actor].aggression = min(1.0, states[actor].aggression + 0.08)
                    states[actor].likely_intents.append("推动票型")
                if any(token in event.content for token in ["先不要急", "都要听", "暂不站死"]):
                    states[actor].risk_tolerance = max(0.0, states[actor].risk_tolerance - 0.05)
                    states[actor].likely_intents.append("保留回退空间")
                for target in mentioned:
                    if target != actor:
                        states[actor].suspicion_scores[target] = min(1.0, states[actor].suspicion_scores.get(target, 0.5) + 0.1)
                        states[actor].current_beliefs.append(f"{target} 值得关注")
            elif event.phase == "vote" and actor in states and event.target:
                states[actor].suspicion_scores[event.target] = min(1.0, states[actor].suspicion_scores.get(event.target, 0.5) + 0.12)
                states[actor].current_beliefs.append(f"投票压力给 {event.target}")

        for dead in state.dead_players:
            for mind in states.values():
                mind.current_beliefs.append(f"{dead} 已出局/死亡，需要重新评估收益")
        return states

    def evaluate_candidate_action(
        self,
        action: CandidateStrategy,
        game_state: GameState,
        mind_states: dict[str, PlayerMindState],
    ) -> ToMEvaluation:
        expected: dict[str, list[str]] = {}
        persuaded: list[str] = []
        misunderstood: list[str] = []
        exposure_votes = 0.0

        template = action.speech_template or ""
        for player, mind in mind_states.items():
            interpretations = self._interpret_for_player(action, mind)
            expected[player] = interpretations
            if mind.reasoning_level >= 1 and any(token in template for token in ["证据", "逻辑", "理由"]):
                persuaded.append(player)
            if mind.reasoning_level == 0 and any(token in action.action for token in ["暂不", "延后", "拆成"]):
                misunderstood.append(player)
            if mind.aggression > 0.65 and any(token in action.action for token in ["暂不", "延后", "不站死"]):
                exposure_votes += 0.1

        persuasion = min(1.0, 0.35 + 0.12 * len(persuaded))
        misunderstanding = min(1.0, 0.15 + 0.15 * len(misunderstood))
        exposure = min(1.0, 0.25 + exposure_votes + (0.15 if "强站边" in action.action else 0.0))
        rank = round(persuasion + 0.25 - 0.45 * exposure - 0.35 * misunderstanding, 3)

        return ToMEvaluation(
            candidate_action=action.action,
            target_players=action.target_players,
            expected_interpretations=expected,
            persuasion_score=round(persuasion, 3),
            exposure_risk=round(exposure, 3),
            misunderstanding_risk=round(misunderstanding, 3),
            vote_impact=self._vote_impact(persuaded, misunderstood),
            recommended_adjustment=self._adjustment(action, misunderstood),
            evidence_refs=[],
            explanation=f"可能说服：{', '.join(persuaded) or '暂无'}；可能误解：{', '.join(misunderstood) or '暂无'}。",
            rank_score=rank,
        )

    def rank_evaluations(self, evaluations: list[ToMEvaluation]) -> list[ToMEvaluation]:
        return sorted(evaluations, key=lambda item: item.rank_score, reverse=True)

    def _interpret_for_player(self, action: CandidateStrategy, mind: PlayerMindState) -> list[str]:
        if mind.reasoning_level == 0:
            base = "更容易被强势发言和明确归票影响。"
        elif mind.reasoning_level == 1:
            base = "会检查发言是否自洽、有没有显性证据。"
        elif mind.reasoning_level == 2:
            base = "会结合票型、收益和互保互踩关系。"
        else:
            base = "会考虑倒钩、做身份和反套路。"
        notes = [base]
        if "暂不" in action.action or "延后" in action.action:
            notes.append("可能理解为谨慎，也可能被激进玩家误读为拖票。")
        if "强推" in action.action or "推动" in action.action:
            notes.append("可能被视为站边明确，但也会提高暴露风险。")
        return notes

    def _adjustment(self, action: CandidateStrategy, misunderstood: list[str]) -> str:
        if misunderstood:
            return "把表达改成先给事实，再给结论，最后说明什么信息会改变你的判断。"
        if "暂不" in action.action:
            return "补一句你不是回避站边，而是在等可验证信息。"
        return "保持短句，明确证据来源和可验证点。"

    def _vote_impact(self, persuaded: list[str], misunderstood: list[str]) -> str:
        if len(persuaded) > len(misunderstood):
            return "可能提高中间位玩家跟随理性复查的概率。"
        if misunderstood:
            return "可能被部分玩家误解为拖票或划水，票型影响不稳定。"
        return "对票型影响中性，主要提升讨论质量。"

    def _mentioned_players(self, text: str) -> list[str]:
        return [item.upper() for item in re.findall(r"\bP\d+\b", text, flags=re.I)]

    def _level_note(self, level: int) -> str:
        notes = {
            0: "直觉/新手型：更看重身份跳和强势发言。",
            1: "基础逻辑型：会看发言自洽和显性证据。",
            2: "博弈关系型：会看票型、收益、互保互踩。",
            3: "高阶博弈型：会考虑倒钩、做身份和反套路。",
        }
        return notes.get(level, notes[1])
