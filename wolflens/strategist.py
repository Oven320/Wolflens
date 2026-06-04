from __future__ import annotations

from .schema import BeliefState, GameConfig, GameState, GoodSideAdvice, WerewolfStrategyAnalysis


class GoodStrategistAgent:
    """Advice from the good-side public-information perspective."""

    def advise(self, config: GameConfig, state: GameState, beliefs: BeliefState) -> GoodSideAdvice:
        alive_beliefs = [beliefs.beliefs[p] for p in state.alive_players if p in beliefs.beliefs]
        ranked = sorted(alive_beliefs, key=lambda b: b.suspicion_score, reverse=True)
        suggestions = []
        for belief in ranked[:3]:
            evidence_ids = [item.evidence_id for item in belief.evidence[:3]]
            suggestions.append(
                {
                    "player": belief.player_id,
                    "reason": f"嫌疑分 {belief.suspicion_score:.2f}，需要优先解释其高风险证据。",
                    "evidence_ids": evidence_ids,
                }
            )

        information_actions = []
        contested_claims = [player for player, claims in state.claims.items() if claims]
        if contested_claims:
            information_actions.append(
                {
                    "action": "要求跳身份玩家给出验人链、投票链和死亡夜逻辑。",
                    "targets": contested_claims,
                    "reason": "身份声明是第一版最强公共信息入口。",
                }
            )
        information_actions.append(
            {
                "action": "让低发言量玩家按顺序给出狼坑和好人坑。",
                "targets": state.alive_players,
                "reason": "强制形成可比对立场，有利于后续矛盾检测。",
            }
        )
        if config.win_condition == "kill_side":
            information_actions.append(
                {
                    "action": "核对神职边和平民边各自还剩多少公开位置，避免边界被连续暴露。",
                    "targets": state.alive_players,
                    "reason": "屠边规则下，单边人数变化会直接影响夜间收益。",
                }
            )
        else:
            information_actions.append(
                {
                    "action": "按总人数和剩余轮次安排归票，减少无理由抗推。",
                    "targets": state.alive_players,
                    "reason": "屠城规则下，需要持续关注总人数、轮次和刀口节奏。",
                }
            )
        if config.has_sheriff:
            information_actions.append(
                {
                    "action": "有警长时单独核对上警、警下、警徽归属和警长归票。",
                    "targets": contested_claims,
                    "reason": "警长信息存在时，警徽流和归票过程可以增加公开信息。",
                }
            )

        risks = [
            {
                "risk": "只按单条发言定罪会被带节奏。",
                "mitigation": "结合 evidence_id、投票链和对跳关系做交叉验证。",
            }
        ]
        if config.mode == "omniscient_replay":
            risks.append({"risk": "上帝视角容易污染复盘建议。", "mitigation": "区分当时可见信息和赛后真实身份。"})
        return GoodSideAdvice(next_vote_suggestions=suggestions, information_gain_actions=information_actions, risks=risks)


class WerewolfStrategistAgent:
    """Game-only analysis of wolf-side strategic options and good-side countermeasures."""

    def analyze(self, config: GameConfig, state: GameState, beliefs: BeliefState) -> WerewolfStrategyAnalysis:
        alive_beliefs = [beliefs.beliefs[p] for p in state.alive_players if p in beliefs.beliefs]
        low_suspicion = sorted(alive_beliefs, key=lambda b: b.suspicion_score)[:2]
        high_suspicion = sorted(alive_beliefs, key=lambda b: b.suspicion_score, reverse=True)[:2]

        options = [
            {
                "option": "倒钩高嫌疑同伴或疑似同伴位，换取中后期信任。",
                "best_when": "场上已有明确高嫌疑目标，且票型不会立刻暴露组织性。",
                "expected_effect": "短期牺牲阵营表面一致性，长期提高个体可信度。",
                "reference_players": [b.player_id for b in high_suspicion],
            },
            {
                "option": "把讨论焦点转到信息缺口最大的玩家。",
                "best_when": "好人阵营正在围绕真实冲突收敛。",
                "expected_effect": "制造多狼坑并稀释关键对跳矛盾。",
                "reference_players": [b.player_id for b in low_suspicion],
            },
        ]
        if config.win_condition == "kill_side":
            options.append(
                {
                    "option": "利用公开身份信息判断哪一边更接近被清空，再安排刀口和抗推节奏。",
                    "best_when": "神职或平民位置已经连续暴露。",
                    "expected_effect": "围绕屠边目标提高每一轮收益。",
                    "reference_players": state.alive_players,
                }
            )
        else:
            options.append(
                {
                    "option": "按总人数和剩余轮次分配刀口、抗推与倒钩位置。",
                    "best_when": "屠城规则需要持续压缩好人总人数。",
                    "expected_effect": "避免只盯单边，保持轮次节奏。",
                    "reference_players": state.alive_players,
                }
            )
        risks = [
            {"risk": "连续跟票会形成 bandwagoning 证据链。", "severity": "medium"},
            {"risk": "伪装成强神位会触发 counterclaim。", "severity": "high" if state.claims else "medium"},
        ]
        countermeasures = [
            {
                "countermeasure": "好人侧要求每个推动投票的人给出独立理由。",
                "why": "降低冲票和跟票的收益。",
            },
            {
                "countermeasure": "把发言结论拆成身份声明、票型、死亡收益三类验证。",
                "why": "防止狼队只在单一叙事上带节奏。",
            },
        ]
        return WerewolfStrategyAnalysis(
            wolf_strategy_options=options,
            expected_risk=risks,
            countermeasures_for_good_side=countermeasures,
        )
