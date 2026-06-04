from __future__ import annotations

from collections import defaultdict

from .i18n import level_label
from .schema import (
    AssumptionSet,
    BeliefState,
    CompactReport,
    CounterfactualResult,
    DetailedReport,
    EvidenceCard,
    GameConfig,
    GameEvent,
    GameState,
    GoodSideAdvice,
    HumanReport,
    Language,
    MissingInfoReport,
    SpeechAnalysis,
    WerewolfStrategyAnalysis,
)
from .style_realizer import humanize_faction_advice


class ReportWriterAgent:
    """Turn structured agent outputs into localized, human-readable replay reports."""

    def write_compact_and_detailed(
        self,
        language: Language,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        missing: MissingInfoReport,
        assumptions: AssumptionSet,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
        evidence_cards: list[EvidenceCard],
        parse_confidence: float,
        evidence_store: dict[str, EvidenceCard] | None = None,
    ) -> tuple[CompactReport, DetailedReport]:
        evidence_store = evidence_store or {card.evidence_id: card for card in evidence_cards}
        compact = self._compact_report(
            language, config, state, missing, assumptions, speech, beliefs, good_advice, wolf_analysis, counterfactuals, evidence_cards, evidence_store, parse_confidence
        )
        detailed = self._detailed_report(
            language, events, missing, assumptions, speech, beliefs, good_advice, wolf_analysis, counterfactuals, evidence_cards
        )
        return compact, detailed

    def _compact_report(
        self,
        language: Language,
        config: GameConfig,
        state: GameState,
        missing: MissingInfoReport,
        assumptions: AssumptionSet,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
        evidence_cards: list[EvidenceCard],
        evidence_store: dict[str, EvidenceCard],
        parse_confidence: float,
    ) -> CompactReport:
        if language == "en":
            titles = {
                "takeaways": "At-a-glance conclusions",
                "risk": "Player risk snapshot",
                "evidence": "Key evidence",
                "actions": "Next actions",
            }
            main_conflict = self._main_conflict_en(state)
            top_player = self._top_review_player(beliefs, state)
            top_missing = self._top_missing(missing, "en")
            takeaways = [
                f"Core conflict: {main_conflict}.",
                f"Review first: {top_player}; this is a review priority, not a definitive accusation.",
                f"Most important missing detail: {top_missing}.",
                f"Reliability: {self._confidence_label(parse_confidence, 'en')} because the log is partial.",
                self._first_question(language, top_player),
            ]
            return CompactReport(
                language="en",
                headline=f"{main_conflict.capitalize()} is the main thread.",
                key_takeaways=takeaways,
                player_risk_cards=self._risk_cards(beliefs, state, "en", evidence_store, config),
                top_evidence=self._top_evidence(evidence_cards, speech, "en"),
                next_actions=self._compact_actions(good_advice, wolf_analysis, "en", top_player, config),
                confidence_note="This report summarizes evidence and assumptions; it does not expose model hidden reasoning.",
                section_titles=titles,
            )

        titles = {
            "takeaways": "一眼复盘",
            "risk": "场上玩家状态",
            "evidence": "关键证据",
            "actions": "下一步建议",
        }
        main_conflict = self._main_conflict_zh(state)
        top_player = self._top_review_player(beliefs, state)
        top_missing = self._top_missing(missing, "zh")
        takeaways = [
            f"当前核心冲突：{main_conflict}。",
            f"当前最值得复查：{top_player}，这是复查优先级，不是定罪结论。",
            f"最影响判断的缺失信息：{top_missing}。",
            self._reliability_takeaway(parse_confidence, missing),
            self._first_question(language, top_player),
        ]
        return CompactReport(
            language="zh",
            headline=f"{main_conflict} 是当前复盘主线。",
            key_takeaways=takeaways,
            player_risk_cards=self._risk_cards(beliefs, state, "zh", evidence_store, config),
            top_evidence=self._top_evidence(evidence_cards, speech, "zh"),
            next_actions=self._compact_actions(good_advice, wolf_analysis, "zh", top_player, config),
            confidence_note="本报告展示结构化证据和分析假设，不展示模型隐藏思维链。",
            section_titles=titles,
        )

    def _detailed_report(
        self,
        language: Language,
        events: list[GameEvent],
        missing: MissingInfoReport,
        assumptions: AssumptionSet,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
        evidence_cards: list[EvidenceCard],
    ) -> DetailedReport:
        return DetailedReport(
            language=language,
            full_timeline=[self._event_line_en(event) if language == "en" else self._event_line_zh(event) for event in events if event.phase != "system"],
            missing_info=self._missing_lines_en(missing) if language == "en" else self._missing_lines_zh(missing),
            assumptions=[f"{item.assumption_id}: {item.text}" if language == "en" else f"{item.assumption_id}：{item.text}" for item in assumptions.assumptions],
            belief_analysis=self._belief_rows(beliefs, GameState(alive_players=[]), language),
            speech_signals=self._speech_signal_rows(speech, language),
            faction_strategies=self._compact_actions(good_advice, wolf_analysis, language, self._top_review_player(beliefs)),
            counterfactuals=self._counterfactual_lines(counterfactuals, language),
            evidence_cards=evidence_cards,
        )

    def write(
        self,
        language: Language,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        missing: MissingInfoReport,
        assumptions: AssumptionSet,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
        parse_confidence: float,
    ) -> HumanReport:
        if language == "en":
            return self._write_en(config, events, state, missing, assumptions, speech, beliefs, good_advice, wolf_analysis, counterfactuals, parse_confidence)
        return self._write_zh(config, events, state, missing, assumptions, speech, beliefs, good_advice, wolf_analysis, counterfactuals, parse_confidence)

    def _write_zh(
        self,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        missing: MissingInfoReport,
        assumptions: AssumptionSet,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
        parse_confidence: float,
    ) -> HumanReport:
        main_conflict = self._main_conflict_zh(state)
        overview = [
            f"本局识别到 {len(config.players)} 名玩家：{self._join(config.players, 'zh')}。",
            f"当前存活玩家：{self._join(state.alive_players, 'zh') or '暂无'}；当前死亡玩家：{self._join(state.dead_players, 'zh') or '暂无'}。",
            f"当前主要冲突：{main_conflict}",
            f"前置规则：{'屠边' if config.win_condition == 'kill_side' else '屠城'}；{'有警长' if config.has_sheriff else '无警长'}。",
            f"当前分析可信度：{self._confidence_label(parse_confidence, 'zh')}。以下结论基于当前可见信息，缺失信息可能影响判断。",
        ]
        completeness = self._missing_lines_zh(missing)
        timeline = [self._event_line_zh(event) for event in events if event.phase != "system"]
        belief_table = self._belief_rows(beliefs, state, "zh")
        conflicts = self._conflict_lines_zh(state, speech)
        next_steps = {
            "好人阵营视角": self._good_advice_zh(good_advice),
            "狼人阵营视角": self._wolf_advice_zh(wolf_analysis),
            "中立复盘视角": [
                "把事实、假设和推测分开记录，避免赛后上帝视角污染当时判断。",
                "优先复查对跳、强推和夜间死亡之间是否形成稳定证据链。",
            ],
        }
        return HumanReport(
            language="zh",
            title="WolfLens 复盘报告",
            overview=overview,
            information_completeness=completeness,
            assumptions=[f"{item.assumption_id}：{item.text}" for item in assumptions.assumptions],
            timeline=timeline,
            belief_table=belief_table,
            key_conflicts=conflicts,
            next_steps=next_steps,
            counterfactuals=self._counterfactual_lines(counterfactuals, "zh"),
            conclusion=self._conclusion_zh(state, beliefs, main_conflict, missing),
            evidence_cards=self._evidence_cards(beliefs, speech, "zh"),
        )

    def _write_en(
        self,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        missing: MissingInfoReport,
        assumptions: AssumptionSet,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        counterfactuals: list[CounterfactualResult],
        parse_confidence: float,
    ) -> HumanReport:
        main_conflict = self._main_conflict_en(state)
        overview = [
            f"The log identifies {len(config.players)} players: {self._join(config.players, 'en')}.",
            f"Alive players: {self._join(state.alive_players, 'en') or 'none'}. Dead players: {self._join(state.dead_players, 'en') or 'none'}.",
            f"Main conflict: {main_conflict}",
            f"Rules: {'kill-side' if config.win_condition == 'kill_side' else 'kill-all'}; {'sheriff enabled' if config.has_sheriff else 'no sheriff'}.",
            f"Current analysis confidence: {self._confidence_label(parse_confidence, 'en')}. These conclusions are based on visible information, and missing details may affect them.",
        ]
        next_steps = {
            "Good-side view": self._good_advice_en(good_advice),
            "Werewolf-side view": self._wolf_advice_en(wolf_analysis),
            "Neutral review view": [
                "Separate facts, assumptions, and speculation to avoid hindsight bias.",
                "Review whether claims, pressure moves, votes, and night deaths form a stable evidence chain.",
            ],
        }
        return HumanReport(
            language="en",
            title="WolfLens Review Report",
            overview=overview,
            information_completeness=self._missing_lines_en(missing),
            assumptions=[f"{item.assumption_id}: {item.text}" for item in assumptions.assumptions],
            timeline=[self._event_line_en(event) for event in events if event.phase != "system"],
            belief_table=self._belief_rows(beliefs, state, "en"),
            key_conflicts=self._conflict_lines_en(state, speech),
            next_steps=next_steps,
            counterfactuals=self._counterfactual_lines(counterfactuals, "en"),
            conclusion=self._conclusion_en(state, beliefs, main_conflict, missing),
            evidence_cards=self._evidence_cards(beliefs, speech, "en"),
        )

    def _belief_rows(self, beliefs: BeliefState, state: GameState, language: Language) -> list[dict[str, str]]:
        rows: list[dict[str, str]] = []
        for player, belief in beliefs.beliefs.items():
            status = self._status(player, state, language) if state.alive_players or state.dead_players else ("未知" if language == "zh" else "Unknown")
            wolf_prob = sum(value for role, value in belief.role_probabilities.items() if role in {"werewolf", "wolf", "evil", "minion"})
            power_prob = sum(value for role, value in belief.role_probabilities.items() if role in {"seer", "witch", "guard"})
            evidence = "、".join(e.evidence_id for e in belief.evidence[:3]) if language == "zh" else ", ".join(e.evidence_id for e in belief.evidence[:3])
            note = self._belief_note(player, belief.suspicion_score, evidence, language)
            if language == "zh":
                rows.append(
                    {
                        "玩家": player,
                        "当前状态": status,
                        "狼人嫌疑": self._score_level(max(belief.suspicion_score, wolf_prob), language),
                        "好人倾向": self._score_level(belief.trust_score, language),
                        "神职可能性": self._score_level(power_prob, language),
                        "置信度": level_label(belief.confidence_level, language),
                        "主要证据": evidence or "暂无强证据",
                        "备注": note,
                    }
                )
            else:
                rows.append(
                    {
                        "Player": player,
                        "Status": status,
                        "Wolf suspicion": self._score_level(max(belief.suspicion_score, wolf_prob), language),
                        "Good-side tendency": self._score_level(belief.trust_score, language),
                        "Power-role chance": self._score_level(power_prob, language),
                        "Confidence": level_label(belief.confidence_level, language),
                        "Main evidence": evidence or "No strong evidence yet",
                        "Note": note,
                    }
                )
        return rows

    def _risk_cards(
        self,
        beliefs: BeliefState,
        state: GameState,
        language: Language,
        evidence_store: dict[str, EvidenceCard] | None = None,
        config: GameConfig | None = None,
    ) -> list[dict[str, str]]:
        rows: list[dict[str, str]] = []
        evidence_store = evidence_store or {}
        ordered = sorted(beliefs.beliefs.values(), key=lambda b: b.suspicion_score, reverse=True)
        for belief in ordered:
            evidence_ids = [e.evidence_id for e in belief.evidence[:3]]
            labels = [evidence_store[eid].short_label for eid in evidence_ids if eid in evidence_store]
            reason = self._risk_reason(belief.player_id, labels, language, config)
            ask = self._risk_question(belief.player_id, labels, language, config)
            if language == "zh":
                rows.append(
                    {
                        "玩家": belief.player_id,
                        "状态": self._status(belief.player_id, state, language),
                        "风险等级": self._risk_level(belief.suspicion_score, language),
                        "主要分析": reason,
                        "建议追问": ask,
                        "evidence_ids": evidence_ids,
                    }
                )
            else:
                rows.append(
                    {
                        "Player": belief.player_id,
                        "Status": self._status(belief.player_id, state, language),
                        "Risk": self._risk_level(belief.suspicion_score, language),
                        "Main analysis": reason,
                        "Suggested question": ask,
                        "evidence_ids": evidence_ids,
                    }
                )
        return rows

    def _top_evidence(self, evidence_cards: list[EvidenceCard], speech: SpeechAnalysis, language: Language) -> list[dict[str, str]]:
        priority = {"counterclaim": 0, "seer_claim": 1, "checked_wolf_claim": 1, "strong_push": 2}
        signal_rank = {signal.event_id: priority.get(signal.signal_type, 5) for signal in speech.signals}
        event_cards = {card.source_event_id: card for card in evidence_cards if card.evidence_id.startswith("EC-")}
        ranked = sorted(event_cards.values(), key=lambda c: (signal_rank.get(c.source_event_id, 4), c.display_order))[:3]
        rows: list[dict[str, str]] = []
        for card in ranked:
            verify = self._verify_prompt(card, language)
            if language == "zh":
                rows.append({"证据": card.short_label, "影响": card.interpretation, "相关玩家": self._join(card.affected_players, language), "需要验证": verify, "evidence_id": card.evidence_id})
            else:
                rows.append({"Evidence": card.short_label, "Impact": card.interpretation, "Affected players": self._join(card.affected_players, language), "Need to verify": verify, "evidence_id": card.evidence_id})
        return rows

    def _speech_signal_rows(self, speech: SpeechAnalysis, language: Language) -> list[dict[str, str]]:
        rows: list[dict[str, str]] = []
        for signal in speech.signals:
            if language == "zh":
                rows.append({"事件": signal.event_id, "玩家": signal.player_id, "信号": self._signal_label(signal.signal_type, language), "置信度": self._score_level(signal.confidence, language)})
            else:
                rows.append({"Event": signal.event_id, "Player": signal.player_id, "Signal": self._signal_label(signal.signal_type, language), "Confidence": self._score_level(signal.confidence, language)})
        return rows

    def _compact_actions(
        self,
        good_advice: GoodSideAdvice,
        wolf_analysis: WerewolfStrategyAnalysis,
        language: Language,
        top_player: str,
        config: GameConfig | None = None,
    ) -> dict[str, list[str]]:
        if language == "en":
            return {
                "Good-side view": [
                    f"Ask {top_player} to explain vote logic, claim alignment, and how the night death changes their view.",
                    "Ask each vote pusher for an independent reason instead of accepting group momentum.",
                ],
                "Wolf-side pressure to watch": [
                    "A wolf-side narrative may exploit missing night-action details to blur the claim conflict.",
                    "Countermeasure: force the discussion back to claims, votes, and death incentives.",
                ],
                "Neutral review": [
                    "Check whether cautious players are being over-penalized.",
                    "Downgrade any claim that lacks event evidence to a possibility.",
                ],
            }
        context = {
            "target": top_player,
            "win_condition": config.win_condition if config else "kill_side",
            "has_sheriff": config.has_sheriff if config else False,
        }
        good = humanize_faction_advice(good_advice, wolf_analysis, "good", context)
        wolf = humanize_faction_advice(good_advice, wolf_analysis, "wolf", context)
        recap = humanize_faction_advice(good_advice, wolf_analysis, "reviewer", context)
        return {
            "好人视角": [good["natural_text"], good["copyable_script"]],
            "狼人视角": [wolf["natural_text"], wolf["copyable_script"]],
            "中立复盘": [recap["natural_text"], recap["copyable_script"]],
        }

    def _top_review_player(self, beliefs: BeliefState, state: GameState | None = None) -> str:
        if not beliefs.beliefs:
            return "暂无"
        candidates = list(beliefs.beliefs.values())
        if state and state.alive_players:
            alive = [belief for belief in candidates if belief.player_id in state.alive_players]
            if alive:
                candidates = alive
        return sorted(candidates, key=lambda b: b.suspicion_score, reverse=True)[0].player_id

    def _top_missing(self, missing: MissingInfoReport, language: Language) -> str:
        items = missing.important or missing.blocking or missing.optional
        if not items:
            return "暂无关键缺失" if language == "zh" else "no major missing item"
        if language == "en":
            return self._translate_missing_message(items[0].message)
        return items[0].message.rstrip("。")

    def _first_question(self, language: Language, top_player: str) -> str:
        if language == "en":
            return f"Best next question: ask {top_player} what evidence would change their vote."
        return f"下一步最建议追问：请 {top_player} 说明什么证据会改变自己的投票。"

    def _risk_level(self, score: float, language: Language) -> str:
        if score < 0.35:
            return "低" if language == "zh" else "Low"
        if score < 0.55:
            return "中" if language == "zh" else "Medium"
        if score < 0.70:
            return "较高" if language == "zh" else "Elevated"
        return "高" if language == "zh" else "High"

    def _risk_action(self, player: str, score: float, evidence: str, language: Language) -> str:
        if not evidence:
            return "补充发言或票型后再判断" if language == "zh" else "Collect more speech or vote evidence first"
        if score >= 0.55:
            return (f"围绕 {evidence} 追问" if language == "zh" else f"Question around {evidence}")
        return "保留观察，不急于归票" if language == "zh" else "Keep under review; do not rush the vote"

    def _risk_reason(self, player: str, labels: list[str], language: Language, config: GameConfig | None = None) -> str:
        if not labels:
            return "当前缺少强证据，先补充发言和票型。" if language == "zh" else "There is no strong evidence yet; collect more speech and vote context."
        if language == "en":
            return f"{player} is tied to {', '.join(labels[:2])}; ask whether this is a firm stance or a temporary read."
        first = labels[0]
        if "强推" in first:
            return f"{player} 明显在推票，但还没把为什么认这条线说透。"
        if "跳预言家" in first or "反跳" in first:
            detail = "验人链和警徽流" if config and config.has_sheriff else "验人链和后续验人顺序"
            return f"{player} 进入身份主线，重点看{detail}能不能闭合。"
        if "投票" in first:
            return f"{player} 已经用票型表达态度，需要补清楚这票的第一理由。"
        return "、".join(labels[:2]) + " 让他值得被复查，但还不能直接写成定罪。"

    def _risk_question(self, player: str, labels: list[str], language: Language, config: GameConfig | None = None) -> str:
        if language == "en":
            if labels:
                return f"Ask {player} to explain {labels[0]} and what would change their vote."
            return f"Ask {player} for a clear wolf pool and trusted-player list."
        if labels:
            label = labels[0]
            if "强推" in label:
                return f"{player}，你推这边的核心理由是哪一个：身份收益、发言漏洞，还是票型？先说最关键的一条。"
            if "跳预言家" in label or "反跳" in label:
                detail = "验人链和警徽流" if config and config.has_sheriff else "验人链和下一验"
                return f"{player}，你的{detail}怎么排？如果你倒牌，场上应该先回头看谁？"
            if "投票" in label:
                return f"{player}，你这票是认逻辑，还是跟着压力走？什么情况你会改票？"
            return f"{player}，你现在认这条线的第一理由是什么？别只说感觉。"
        return f"请 {player} 给出狼坑、好人坑和投票理由。"

    def _reliability_takeaway(self, parse_confidence: float, missing: MissingInfoReport) -> str:
        important = [item.message.rstrip("。") for item in missing.important + missing.blocking]
        if parse_confidence >= 0.8 and not important:
            return "当前分析可靠性：较高。分析：关键事件链比较完整，缺口不影响主线判断。"
        if parse_confidence >= 0.55:
            if important:
                return "当前分析可靠性：中等。分析：能看到主线和部分票型，但缺少" + "、".join(important[:3]) + "。"
            return "当前分析可靠性：中等。分析：日志仍是概述文本，部分发言不是原文。"
        return "当前分析可靠性：偏低。分析：玩家、角色或事件链缺失较多，只能给复盘方向。"

    def _verify_prompt(self, card: EvidenceCard, language: Language) -> str:
        players = self._join(card.affected_players, language)
        if language == "en":
            return f"Who benefits after this event, especially {players or 'the involved players'}?"
        return f"此事件后谁最受益，尤其是 {players or '相关玩家'}？"

    def _event_line_zh(self, event: GameEvent) -> str:
        if event.phase == "speech":
            return f"{event.event_id}：{event.actor} 发言：{event.content}"
        if event.phase == "vote":
            return f"{event.event_id}：{event.actor} 投票给 {event.target}。"
        if event.phase == "death":
            target = event.target or event.actor or "未知玩家"
            return f"{event.event_id}：{target} 出局或死亡。"
        if event.phase == "night":
            return f"{event.event_id}：夜晚阶段信息：{event.content or '未提供具体行动'}。"
        return f"{event.event_id}：{event.content or event.phase}"

    def _event_line_en(self, event: GameEvent) -> str:
        if event.phase == "speech":
            return f"{event.event_id}: {event.actor} said: {event.content}"
        if event.phase == "vote":
            return f"{event.event_id}: {event.actor} voted for {event.target}."
        if event.phase == "death":
            target = event.target or event.actor or "unknown player"
            return f"{event.event_id}: {target} was eliminated or died."
        if event.phase == "night":
            return f"{event.event_id}: Night phase: {event.content or 'no detailed action provided'}."
        return f"{event.event_id}: {event.content or event.phase}"

    def _conflict_lines_zh(self, state: GameState, speech: SpeechAnalysis) -> list[str]:
        lines: list[str] = []
        role_claimers: dict[str, list[str]] = defaultdict(list)
        for player, roles in state.claims.items():
            for role in roles:
                role_claimers[role].append(player)
        for role, players in role_claimers.items():
            if len(players) > 1:
                ev_ids = [s.event_id for s in speech.signals if s.player_id in players and s.signal_type in {"claim", "counterclaim"}]
                lines.append(f"身份对跳冲突：{self._join(players, 'zh')} 都声称或暗示 {self._role_label(role, 'zh')}。证据：{self._join(sorted(set(ev_ids)), 'zh')}。影响：这是当前最核心的信息冲突。")
        for signal in speech.signals:
            if signal.signal_type in {"strong_push", "pressure_move", "contradiction", "perspective_slip", "over-defense"}:
                lines.append(f"{signal.player_id} 出现 {self._signal_label(signal.signal_type, 'zh')} 信号。证据：{signal.event_id}。影响：需要结合后续投票和死亡信息复查。")
        return lines or ["暂未识别到强冲突；当前报告更依赖投票、死亡和身份声明。"]

    def _conflict_lines_en(self, state: GameState, speech: SpeechAnalysis) -> list[str]:
        lines: list[str] = []
        role_claimers: dict[str, list[str]] = defaultdict(list)
        for player, roles in state.claims.items():
            for role in roles:
                role_claimers[role].append(player)
        for role, players in role_claimers.items():
            if len(players) > 1:
                ev_ids = [s.event_id for s in speech.signals if s.player_id in players and s.signal_type in {"claim", "counterclaim"}]
                lines.append(f"Role-claim conflict: {self._join(players, 'en')} both claimed or implied {self._role_label(role, 'en')}. Evidence: {self._join(sorted(set(ev_ids)), 'en')}. Impact: this is the central information conflict.")
        for signal in speech.signals:
            if signal.signal_type in {"strong_push", "pressure_move", "contradiction", "perspective_slip", "over-defense"}:
                lines.append(f"{signal.player_id} showed a {self._signal_label(signal.signal_type, 'en')} signal. Evidence: {signal.event_id}. Impact: review it together with later votes and deaths.")
        return lines or ["No strong conflict was detected yet; the report relies more on votes, deaths, and explicit claims."]

    def _good_advice_zh(self, advice: GoodSideAdvice) -> list[str]:
        natural = humanize_faction_advice(advice, perspective="good")
        return [natural["natural_text"], natural["copyable_script"]]

    def _good_advice_en(self, advice: GoodSideAdvice) -> list[str]:
        lines = [
            f"Review {item.get('player')} first. The current public evidence makes this slot worth questioning, but it is not a definitive accusation. Evidence: {self._join(item.get('evidence_ids', []), 'en') or 'none'}."
            for item in advice.next_vote_suggestions[:3]
        ]
        lines.append("Ask claimants to explain their check chain, vote chain, and night-death logic.")
        lines.append("Ask low-information players to state both their wolf candidates and trusted players.")
        return [line for line in lines if line]

    def _wolf_advice_zh(self, analysis: WerewolfStrategyAnalysis) -> list[str]:
        natural = humanize_faction_advice(wolf_advice=analysis, perspective="wolf")
        return [natural["natural_text"], natural["copyable_script"]]

    def _wolf_advice_en(self, analysis: WerewolfStrategyAnalysis) -> list[str]:
        return [
            "In-game wolf-side option: distance from a highly suspicious partner to gain later trust. Risk: the vote chain may expose the timing.",
            "In-game wolf-side option: redirect discussion toward low-information players. Risk: good-side reviewers can demand independent reasons.",
            "Good-side countermeasure: require each vote pusher to give an independent reason.",
            "Good-side countermeasure: separate claims, votes, and night-death incentives before deciding who to trust.",
        ]

    def _counterfactual_lines(self, counterfactuals: list[CounterfactualResult], language: Language) -> list[str]:
        lines: list[str] = []
        for result in counterfactuals:
            if language == "zh":
                lines.append(f"情景：{result.scenario}。这是基于当前信息的推演，不是确定预测。")
                for route in result.routes:
                    lines.append(f"- 可能走向：{route.route} 影响方向：{self._likelihood(route.qualitative_likelihood, language)}。依据：{route.rationale}")
            else:
                lines.append("Scenario: if the first major vote had eliminated a different target. This is an information-based exploration, not a deterministic prediction.")
                english_routes = [
                    "More information becomes available because the new target and their voters must explain the shift.",
                    "The good side may lose tempo if the new target is a low-information good player.",
                    "A fast coordinated switch may expose a clearer bandwagoning pattern.",
                ]
                for route, text in zip(result.routes, english_routes, strict=False):
                    lines.append(f"- Possible route: {text} Directional likelihood: {self._likelihood(route.qualitative_likelihood, language)}.")
        return lines

    def _conclusion_zh(self, state: GameState, beliefs: BeliefState, main_conflict: str, missing: MissingInfoReport) -> list[str]:
        high = sorted(beliefs.beliefs.values(), key=lambda b: b.suspicion_score, reverse=True)[:1]
        top = high[0].player_id if high else "暂无"
        first_death = state.dead_players[0] if state.dead_players else "暂无明确死亡事件"
        return [
            f"本局最大冲突是：{main_conflict}",
            f"当前最值得优先复查的玩家是 {top}，但这不是定罪结论。",
            f"关键转折来自 {first_death} 的出局/死亡及其对身份声明链的影响。",
            f"当前不确定性主要来自：{self._join([item.message for item in missing.important[:3]], 'zh') or '暂无关键缺失'}。",
        ]

    def _conclusion_en(self, state: GameState, beliefs: BeliefState, main_conflict: str, missing: MissingInfoReport) -> list[str]:
        high = sorted(beliefs.beliefs.values(), key=lambda b: b.suspicion_score, reverse=True)[:1]
        top = high[0].player_id if high else "none"
        first_death = state.dead_players[0] if state.dead_players else "no clear death event"
        return [
            f"The biggest conflict is: {main_conflict}",
            f"The player most worth reviewing first is {top}, but this is not a definitive accusation.",
            f"The key turning point comes from {first_death} and its effect on the claim chain.",
            f"Main uncertainty comes from: {self._join([self._translate_missing_message(item.message) for item in missing.important[:3]], 'en') or 'no major missing item'}.",
        ]

    def _evidence_cards(self, beliefs: BeliefState, speech: SpeechAnalysis, language: Language) -> list[dict[str, str]]:
        cards: list[dict[str, str]] = []
        for signal in speech.signals[:8]:
            if language == "zh":
                cards.append({"证据": signal.evidence_id, "事件": signal.event_id, "玩家": signal.player_id, "含义": self._signal_label(signal.signal_type, language)})
            else:
                cards.append({"Evidence": signal.evidence_id, "Event": signal.event_id, "Player": signal.player_id, "Meaning": self._signal_label(signal.signal_type, language)})
        if not cards:
            for belief in beliefs.beliefs.values():
                for ev in belief.evidence[:1]:
                    cards.append({"证据" if language == "zh" else "Evidence": ev.evidence_id, "事件" if language == "zh" else "Event": ev.event_id, "含义" if language == "zh" else "Meaning": ev.text})
        return cards

    def _missing_lines_zh(self, missing: MissingInfoReport) -> list[str]:
        lines = ["已识别信息：玩家、角色配置、部分发言、部分投票和死亡事件会进入本次复盘。"]
        for title, items in [("关键缺失但仍可继续推理", missing.important), ("非关键缺失", missing.optional), ("阻塞性缺失", missing.blocking)]:
            if items:
                lines.append(f"{title}：" + "；".join(item.message for item in items))
        return lines

    def _missing_lines_en(self, missing: MissingInfoReport) -> list[str]:
        lines = ["Recognized information: players, role setup, some speeches, votes, and death events are used in this review."]
        for title, items in [("Important but non-blocking gaps", missing.important), ("Optional gaps", missing.optional), ("Blocking gaps", missing.blocking)]:
            if items:
                lines.append(f"{title}: " + "; ".join(self._translate_missing_message(item.message) for item in items))
        return lines

    def _main_conflict_zh(self, state: GameState) -> str:
        for players in self._claim_groups(state).values():
            if len(players) > 1:
                return f"{self._join(players, 'zh')} 之间的身份对跳"
        return "暂无明确对跳，主要观察投票与死亡收益"

    def _main_conflict_en(self, state: GameState) -> str:
        for players in self._claim_groups(state).values():
            if len(players) > 1:
                return f"role-claim conflict between {self._join(players, 'en')}"
        return "no explicit counterclaim yet; focus on votes and death incentives"

    def _claim_groups(self, state: GameState) -> dict[str, list[str]]:
        groups: dict[str, list[str]] = defaultdict(list)
        for player, roles in state.claims.items():
            for role in roles:
                groups[role].append(player)
        return groups

    def _status(self, player: str, state: GameState, language: Language) -> str:
        alive = player in state.alive_players
        if language == "zh":
            return "存活" if alive else "死亡/出局"
        return "Alive" if alive else "Dead/eliminated"

    def _score_level(self, score: float, language: Language) -> str:
        if score >= 0.66:
            return "高" if language == "zh" else "High"
        if score >= 0.45:
            return "中" if language == "zh" else "Medium"
        return "低" if language == "zh" else "Low"

    def _confidence_label(self, score: float, language: Language) -> str:
        return self._score_level(score, language)

    def _belief_note(self, player: str, suspicion: float, evidence: str, language: Language) -> str:
        if language == "zh":
            if evidence:
                return f"{player} 的判断主要来自 {evidence}，需要结合后续信息复查。"
            return f"{player} 当前缺少强证据，不宜过度推断。"
        if evidence:
            return f"{player}'s assessment mainly comes from {evidence}; review with later information."
        return f"{player} has no strong evidence yet, so avoid over-reading."

    def _signal_label(self, signal_type: str, language: Language) -> str:
        zh = {
            "claim": "身份声明",
            "counterclaim": "对跳",
            "contradiction": "前后矛盾",
            "over-defense": "过度防御",
            "bandwagoning": "跟风/冲票",
            "perspective_slip": "视角泄露",
            "pressure_move": "强推/施压",
            "strong_push": "强推/施压",
            "seer_claim": "预言家声明",
            "checked_wolf_claim": "查杀声明",
            "cautious_analysis": "谨慎分析",
        }
        en = {
            "claim": "claim",
            "counterclaim": "counterclaim",
            "contradiction": "contradiction",
            "over-defense": "over-defense",
            "bandwagoning": "bandwagoning",
            "perspective_slip": "perspective slip",
            "pressure_move": "pressure move",
            "strong_push": "strong push",
            "seer_claim": "seer claim",
            "checked_wolf_claim": "checked-wolf claim",
            "cautious_analysis": "cautious analysis",
        }
        return (zh if language == "zh" else en).get(signal_type, signal_type)

    def _role_label(self, role: str, language: Language) -> str:
        zh = {"seer": "预言家", "werewolf": "狼人", "witch": "女巫", "villager": "村民", "guard": "守卫"}
        en = {"seer": "seer", "werewolf": "werewolf", "witch": "witch", "villager": "villager", "guard": "guard"}
        return (zh if language == "zh" else en).get(role, role)

    def _likelihood(self, value: str, language: Language) -> str:
        zh = {"low": "较低", "medium": "中等", "high": "较高"}
        en = {"low": "low", "medium": "medium", "high": "high"}
        return (zh if language == "zh" else en).get(value, value)

    def _join(self, items: list[str], language: Language) -> str:
        if not items:
            return ""
        sep = "、" if language == "zh" else ", "
        return sep.join(str(item) for item in items)

    def _translate_missing_message(self, message: str) -> str:
        mapping = {
            "没有完整投票结果。": "full vote records are missing",
            "没有说明平票或归票规则。": "tie-break or vote-resolution rules are missing",
            "缺少夜晚行动细节。": "night action details are missing",
            "没有最终身份信息。": "final roles are missing",
            "没有女巫是否用药的信息。": "witch potion usage is missing",
            "没有完整发言顺序。": "full speech order is missing",
            "没有玩家昵称。": "player nicknames are missing",
            "部分发言是概述而非原文。": "some speeches are summaries rather than verbatim quotes",
        }
        return mapping.get(message, message)
