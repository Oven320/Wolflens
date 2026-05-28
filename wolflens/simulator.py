from __future__ import annotations

from collections import Counter

from .schema import CounterfactualResult, CounterfactualRoute, CounterfactualScenario, GameEvent, GameState


class CounterfactualSimulator:
    """Lightweight qualitative counterfactual simulator."""

    def simulate(
        self,
        events: list[GameEvent],
        state: GameState,
        scenarios: list[CounterfactualScenario] | None = None,
    ) -> list[CounterfactualResult]:
        scenarios = scenarios or [self._default_vote_scenario(state)]
        return [self._simulate_one(events, state, scenario) for scenario in scenarios if scenario]

    def _default_vote_scenario(self, state: GameState) -> CounterfactualScenario | None:
        actual = self._first_eliminated_after_vote(state)
        if actual:
            rival = self._find_main_rival(actual, state)
            if rival:
                return CounterfactualScenario(
                    description=f"如果第一轮出局的是 {rival} 而不是 {actual}",
                    replace_event_id=None,
                    new_target=rival,
                )
            return CounterfactualScenario(
                description=f"如果第一轮没有立即出局 {actual}，而是延后一天观察",
                replace_event_id=None,
                new_target=None,
            )
        if state.alive_players:
            return CounterfactualScenario(description="如果首日没有形成集中票型，而是延长发言轮次")
        return None

    def _first_eliminated_after_vote(self, state: GameState) -> str | None:
        vote_rounds = sorted(state.votes)
        if not vote_rounds:
            return state.dead_players[0] if state.dead_players else None
        first_vote_round = vote_rounds[0]
        for death in state.deaths:
            try:
                if int(death.get("round_id", -1)) >= first_vote_round:
                    return death.get("player")
            except (TypeError, ValueError):
                continue
        return None

    def _find_main_rival(self, actual: str, state: GameState) -> str | None:
        claim_groups: dict[str, list[str]] = {}
        for player, roles in state.claims.items():
            for role in roles:
                claim_groups.setdefault(role, []).append(player)
        for players in claim_groups.values():
            if actual in players:
                rivals = [player for player in players if player != actual]
                if rivals:
                    return rivals[0]
        for round_id in sorted(state.votes):
            counts = Counter(state.votes[round_id].values())
            ordered = [target for target, _ in counts.most_common()]
            if actual in ordered:
                for target in ordered:
                    if target != actual:
                        return target
        return None

    def _simulate_one(
        self,
        events: list[GameEvent],
        state: GameState,
        scenario: CounterfactualScenario,
    ) -> CounterfactualResult:
        vote_evidence = [event.event_id for event in events if event.phase == "vote"][:4]
        if scenario.new_target:
            routes = [
                CounterfactualRoute(
                    route=f"身份链重排路线：若 {scenario.new_target} 先出局，原本与其对立的玩家会暂时获得更强叙事空间。",
                    qualitative_likelihood="medium",
                    rationale="对跳或对立票型中的另一方出局，会改变次日追问重点，但不能直接证明留场者为真。",
                    evidence_ids=vote_evidence,
                ),
                CounterfactualRoute(
                    route="夜死验证路线：次夜死亡会成为判断首日出局是否正确的关键补充信息。",
                    qualitative_likelihood="medium",
                    rationale="缺少夜晚行动时，夜死只能提供影响方向，不能给出确定胜率。",
                    evidence_ids=vote_evidence,
                ),
                CounterfactualRoute(
                    route="票型暴露路线：如果改票过程出现快速跟随，可能更清楚地暴露站边关系。",
                    qualitative_likelihood="low",
                    rationale="需要逐票时间戳和发言顺序才能验证是否为组织性冲票。",
                    evidence_ids=vote_evidence,
                ),
            ]
        else:
            routes = [
                CounterfactualRoute(
                    route="延后观察路线：不立即出局当前目标，换取更多发言、查验或夜死信息。",
                    qualitative_likelihood="medium",
                    rationale="这能增加信息量，但也可能给狼人阵营更多操作空间。",
                    evidence_ids=vote_evidence,
                ),
                CounterfactualRoute(
                    route="节奏丢失路线：如果当前目标确实高风险，延后处理可能让好人阵营失去轮次主动权。",
                    qualitative_likelihood="medium",
                    rationale="当前版本不模拟完整技能，因此只输出影响方向。",
                    evidence_ids=vote_evidence,
                ),
            ]
        return CounterfactualResult(
            scenario=scenario.description,
            routes=routes,
            limitations=[
                "当前模拟不计算精确胜率。",
                "未建模完整夜晚技能、玩家风格和长期记忆。",
                "后续可扩展为 Monte Carlo rollout 或 STRATEGIST-like bi-level tree search。",
            ],
        )
