from __future__ import annotations

from .schema import (
    AnalysisReport,
    BeliefState,
    CounterfactualResult,
    GameConfig,
    GameState,
    GoodSideAdvice,
    HumanReport,
    Language,
    MissingInfoReport,
    RuleCheckResult,
    SpeechAnalysis,
    WerewolfStrategyAnalysis,
)


class MetaReviewerAgent:
    """Aggregate agent outputs, sanity-check consistency, and produce the final report."""

    def review(
        self,
        config: GameConfig,
        rule_check: RuleCheckResult,
        state: GameState,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
    ) -> AnalysisReport:
        key_conflicts = self._key_conflicts(state, speech)
        turning_points = self._turning_points(state, beliefs)
        role_inference = {
            player: {
                "role_probabilities": belief.role_probabilities,
                "suspicion_score": belief.suspicion_score,
                "trust_score": belief.trust_score,
                "evidence_ids": [e.evidence_id for e in belief.evidence],
                "omniscient_role": config.hidden_roles.get(player) if config.mode == "omniscient_replay" else None,
            }
            for player, belief in beliefs.beliefs.items()
        }

        advice_top = [item["player"] for item in good_advice.next_vote_suggestions[:2]]
        summary = (
            f"本局共有 {len(config.players)} 名玩家，当前存活 {len(state.alive_players)} 人。"
            f"公共信息下优先复查对象为 {', '.join(advice_top) if advice_top else '暂无'}。"
        )
        if speech.used_llm:
            summary += " 发言分析使用了 LLM。"
        else:
            summary += " 发言分析使用本地规则 fallback。"

        research_notes = [
            "Werewolf Arena / AvalonBench 更偏 benchmark 与 self-play；WolfLens v0.1 偏应用型复盘。",
            "ReAct、Reflexion 和 Generative Agents 启发了可解释证据、反思和记忆接口。",
            "STRATEGIST/MCTS 类方法适合作为未来反事实推演增强路线。",
        ]
        warnings = rule_check.warnings + beliefs.notes + speech.notes
        return AnalysisReport(
            summary=summary,
            timeline=state.timeline,
            role_inference=role_inference,
            key_conflicts=key_conflicts,
            strategic_advice={
                "good_side": good_advice.model_dump(),
                "werewolf_side": wolf_analysis.model_dump(),
            },
            counterfactuals=[item.model_dump() for item in counterfactuals],
            turning_points=turning_points,
            research_notes=research_notes,
            warnings=warnings,
        )

    def audit_human_report(
        self,
        report: HumanReport,
        missing: MissingInfoReport,
        language: Language,
    ) -> list[str]:
        warnings: list[str] = []
        joined = "\n".join(
            report.overview
            + report.information_completeness
            + report.assumptions
            + report.timeline
            + report.key_conflicts
            + report.counterfactuals
            + report.conclusion
        )
        absolute_terms = ["一定是", "必然", "铁狼", "confirmed wolf", "definitely", "certainly"]
        if any(term in joined for term in absolute_terms):
            warnings.append("报告中存在过度绝对的措辞，建议改成倾向性表达。" if language == "zh" else "The report contains over-certain wording; use tendency-based wording.")
        if missing.important and not report.assumptions:
            warnings.append("报告没有展示关键缺失信息对应的分析假设。" if language == "zh" else "The report does not show assumptions for important missing information.")
        if language == "zh":
            english_headers = ["Game State", "Role Probability", "Counterfactual Exploration", "Review Report"]
            if any(header in joined for header in english_headers):
                warnings.append("中文报告中疑似存在英文界面标题。")
        else:
            chinese_markers = ["局势概览", "身份倾向", "关键矛盾", "复盘结论"]
            if any(marker in joined for marker in chinese_markers):
                warnings.append("English report appears to contain Chinese section titles.")
        evidence_mentions = joined.count("E")
        if evidence_mentions == 0 and report.timeline:
            warnings.append("报告缺少事件证据引用。" if language == "zh" else "The report lacks event evidence references.")
        return warnings

    def _key_conflicts(self, state: GameState, speech: SpeechAnalysis) -> list[dict]:
        conflicts: list[dict] = []
        role_to_players: dict[str, list[str]] = {}
        for player, roles in state.claims.items():
            for role in roles:
                role_to_players.setdefault(role, []).append(player)
        for role, players in role_to_players.items():
            if len(players) > 1:
                conflicts.append(
                    {
                        "type": "counterclaim",
                        "description": f"多人声明 {role}: {', '.join(players)}。",
                        "players": players,
                        "evidence_ids": [
                            signal.evidence_id
                            for signal in speech.signals
                            if signal.player_id in players and signal.signal_type in {"claim", "counterclaim"}
                        ],
                    }
                )
        contradiction_signals = [s for s in speech.signals if s.signal_type in {"contradiction", "perspective_slip"}]
        for signal in contradiction_signals:
            conflicts.append(
                {
                    "type": signal.signal_type,
                    "description": signal.description,
                    "players": [signal.player_id],
                    "evidence_ids": [signal.evidence_id],
                }
            )
        return conflicts

    def _turning_points(self, state: GameState, beliefs: BeliefState) -> list[dict]:
        points = []
        if state.deaths:
            first_death = state.deaths[0]
            points.append(
                {
                    "event_id": first_death["event_id"],
                    "description": f"{first_death['player']} 出局改变了公共状态。",
                    "why_it_matters": "死亡事件会影响存活票数、身份声明可信度和后续夜晚收益判断。",
                }
            )
        high = sorted(beliefs.beliefs.values(), key=lambda b: b.suspicion_score, reverse=True)[:1]
        if high and high[0].evidence:
            points.append(
                {
                    "event_id": high[0].evidence[0].event_id,
                    "description": f"{high[0].player_id} 成为最高嫌疑位。",
                    "why_it_matters": high[0].evidence[0].text,
                    "evidence_id": high[0].evidence[0].evidence_id,
                }
            )
        return points
