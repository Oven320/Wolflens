from __future__ import annotations

from collections import Counter

from .player_state import get_death_records
from .schema import BeliefState, EvidenceCard, GameConfig, GameEvent, GameState, SpeechAnalysis


class EvidenceBuilder:
    """Convert events and social signals into compact, UI-friendly evidence cards."""

    def build(
        self,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        config: GameConfig | None = None,
    ) -> list[EvidenceCard]:
        cards: list[EvidenceCard] = []
        signal_by_event = {signal.event_id: signal for signal in speech.signals}
        vote_counts = {round_id: Counter(votes.values()) for round_id, votes in state.votes.items()}

        for order, event in enumerate(events, start=1):
            if event.phase == "system":
                continue
            event_signals = [signal for signal in speech.signals if signal.event_id == event.event_id]
            primary_signal = event_signals[0] if event_signals else None
            card = self._card_from_event(
                event,
                signal_type=primary_signal.signal_type if primary_signal else None,
                vote_counts=vote_counts,
                display_order=order,
                config=config,
            )
            if card:
                card.agent_source = sorted({"SpeechSignalAgent"} if event_signals else {"StateTracker"})
                cards.append(card)

        return cards

    def build_store(
        self,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        config: GameConfig | None = None,
    ) -> dict[str, EvidenceCard]:
        cards = self.build(events, state, speech, config=config)
        store = {card.evidence_id: card for card in cards}
        by_event = {card.source_event_id: card for card in cards}
        event_lookup = {event.event_id: event for event in events}

        for signal in speech.signals:
            base = by_event.get(signal.event_id)
            event = event_lookup.get(signal.event_id)
            store[signal.evidence_id] = self._derived_card_from_signal(signal.evidence_id, signal.signal_type, signal.player_id, base, event)

        for belief in beliefs.beliefs.values():
            for evidence in belief.evidence:
                base = by_event.get(evidence.event_id)
                event = event_lookup.get(evidence.event_id)
                store[evidence.evidence_id] = self._derived_card_from_belief(evidence.evidence_id, belief.player_id, evidence.text, base, event)

        return store

    def _card_from_event(
        self,
        event: GameEvent,
        signal_type: str | None,
        vote_counts: dict[int, Counter],
        display_order: int,
        config: GameConfig | None = None,
    ) -> EvidenceCard | None:
        if event.phase == "speech":
            players = [p for p in [event.actor, event.target] if p]
            fact = f"{event.actor}：{event.content}"
            interpretation = self._speech_interpretation(event, signal_type)
            affected = sorted(set(players + self._mentioned_players(event.content)))
            short_label = self._short_label_for_speech(event, signal_type)
            return EvidenceCard(
                evidence_id=f"EC-{event.event_id}",
                source_event_id=event.event_id,
                short_label=short_label,
                source_text=event.content,
                fact=fact,
                interpretation=interpretation,
                uncertainty="medium",
                affected_players=affected,
                supports=[event.actor] if signal_type in {"cautious_analysis", "claim"} and event.actor else [],
                weakens=[],
                agent_source=["SpeechSignalAgent"],
                importance=self._importance(signal_type),
                display_order=display_order,
            )
        if event.phase == "vote" and event.actor and event.target:
            count = vote_counts.get(event.round_id, Counter()).get(event.target, 0)
            return EvidenceCard(
                evidence_id=f"EC-{event.event_id}",
                source_event_id=event.event_id,
                short_label=f"{event.actor} 投票给 {event.target}",
                source_text=event.content,
                fact=f"{event.actor} 投票给 {event.target}",
                interpretation=f"该票进入 R{event.round_id} 的 {event.target} 票型；当前识别到 {count} 票。",
                uncertainty="medium",
                affected_players=[event.actor, event.target],
                supports=[],
                weakens=[event.target],
                agent_source=["StateTracker", "BeliefTrackerAgent"],
                importance="supporting",
                display_order=display_order,
            )
        if event.phase == "death":
            records = get_death_records(event)
            if not records:
                return None
            targets = [record["player"] for record in records]
            labels = [f"{record['player']} {record['label']}" for record in records]
            if config and config.win_condition == "kill_all":
                interpretation = "屠城规则下，死亡/出局会压缩总人数和剩余轮次；缺少夜晚行动时不能直接定性。"
            else:
                interpretation = "屠边规则下，死亡/出局会改变神职边、平民边和后续票型收益；缺少夜晚行动时不能直接定性。"
            return EvidenceCard(
                evidence_id=f"EC-{event.event_id}",
                source_event_id=event.event_id,
                short_label="、".join(labels),
                source_text=event.content,
                fact=f"{'、'.join(targets)} 出局或死亡",
                interpretation=interpretation,
                uncertainty="medium",
                affected_players=targets,
                supports=[],
                weakens=targets,
                agent_source=["StateTracker", "CounterfactualSimulator"],
                importance="core",
                display_order=display_order,
            )
        return None

    def _derived_card_from_signal(
        self,
        evidence_id: str,
        signal_type: str,
        player: str,
        base: EvidenceCard | None,
        event: GameEvent | None,
    ) -> EvidenceCard:
        source_event_id = event.event_id if event else (base.source_event_id if base else "unknown")
        source_text = event.content if event else (base.source_text if base else "")
        return EvidenceCard(
            evidence_id=evidence_id,
            source_event_id=source_event_id,
            short_label=self._short_label_for_signal(player, signal_type, source_text),
            source_text=source_text,
            fact=base.fact if base else source_text,
            interpretation=self._signal_interpretation(signal_type, player),
            uncertainty="medium",
            affected_players=sorted(set(([player] if player else []) + self._mentioned_players(source_text))),
            supports=base.supports if base else [],
            weakens=base.weakens if base else [],
            agent_source=["SpeechSignalAgent"],
            importance=self._importance(signal_type),
            display_order=base.display_order if base else 999,
        )

    def _derived_card_from_belief(
        self,
        evidence_id: str,
        player: str,
        evidence_text: str,
        base: EvidenceCard | None,
        event: GameEvent | None,
    ) -> EvidenceCard:
        source_event_id = event.event_id if event else (base.source_event_id if base else "unknown")
        source_text = event.content if event else (base.source_text if base else evidence_text)
        return EvidenceCard(
            evidence_id=evidence_id,
            source_event_id=source_event_id,
            short_label=base.short_label if base else self._fallback_label(source_text, player),
            source_text=source_text,
            fact=base.fact if base else source_text,
            interpretation=evidence_text.split(":", 1)[-1].strip(),
            uncertainty="medium",
            affected_players=sorted(set(([player] if player else []) + self._mentioned_players(source_text))),
            supports=[f"{player} 需要解释该行为"],
            weakens=[],
            agent_source=["BeliefTrackerAgent"],
            importance=base.importance if base else "supporting",
            display_order=base.display_order if base else 999,
        )

    def _speech_interpretation(self, event: GameEvent, signal_type: str | None) -> str:
        content = event.content
        if signal_type == "seer_claim":
            return "身份声明：需要结合查验链、夜死和对跳关系验证。"
        if signal_type == "checked_wolf_claim":
            return "查杀声明：形成明确指控，但不等同于普通强推。"
        if signal_type == "strong_push":
            return "强推信号：需要追问其投票理由和站边依据。"
        if signal_type == "cautious_analysis":
            return "谨慎分析：倾向于延迟站边，通常不应单独提高嫌疑。"
        if "反跳" in content or "counterclaim" in content.lower():
            return "对跳信号：这是当前身份冲突主线。"
        return "公共发言：作为后续身份倾向和矛盾分析的证据。"

    def _signal_interpretation(self, signal_type: str, player: str) -> str:
        mapping = {
            "seer_claim": f"{player} 形成预言家身份声明，需要结合对跳和夜死验证。",
            "checked_wolf_claim": f"{player} 提出查杀/狼人指认，是身份链核心证据。",
            "strong_push": f"{player} 对目标形成强施压信号，需要解释站边理由。",
            "cautious_analysis": f"{player} 倾向谨慎听取双方信息，不应单独视为高嫌疑。",
            "counterclaim": f"{player} 处在对跳关系中，是核心冲突证据。",
        }
        return mapping.get(signal_type, f"{player} 的发言被识别为 {signal_type}。")

    def _short_label_for_speech(self, event: GameEvent, signal_type: str | None) -> str:
        return self._short_label_for_signal(event.actor or "未知玩家", signal_type or "", event.content)

    def _short_label_for_signal(self, player: str, signal_type: str, text: str) -> str:
        mentioned = [p for p in self._mentioned_players(text) if p != player]
        target = mentioned[0] if mentioned else ""
        has_seer = "预言家" in text or "seer" in text.lower()
        has_check = "查杀" in text or "was a wolf" in text.lower() or "is a wolf" in text.lower()
        has_push = "强推" in text or "必须投" in text or "strongly pushed" in text.lower() or "must vote" in text.lower()
        if signal_type == "seer_claim" or (signal_type in {"claim", ""} and has_seer):
            return f"{player} 跳预言家"
        if signal_type == "checked_wolf_claim" or has_check:
            return f"{player} 查杀 {target}" if target else f"{player} 提出查杀"
        if signal_type == "strong_push":
            return f"{player} 强推 {target}" if target else f"{player} 强推投票"
        if has_push:
            return f"{player} 强推 {target}" if target else f"{player} 强推投票"
        if signal_type == "cautious_analysis":
            return f"{player} 建议暂缓站边"
        if signal_type == "counterclaim":
            return f"{player} 反跳预言家" if "反跳" in text or "counterclaim" in text.lower() else f"{player} 参与对跳"
        if "出局" in text or "eliminated" in text.lower():
            return f"{target or player} 出局"
        return self._fallback_label(text, player)

    def _fallback_label(self, text: str, player: str) -> str:
        compact = text.strip().replace("\n", " ")
        if len(compact) > 18:
            compact = compact[:18] + "..."
        return compact or f"{player} 相关证据"

    def _importance(self, signal_type: str | None) -> str:
        if signal_type in {"counterclaim", "seer_claim", "checked_wolf_claim", "strong_push"}:
            return "core"
        if signal_type in {"cautious_analysis", "claim"}:
            return "supporting"
        return "minor"

    def _mentioned_players(self, text: str) -> list[str]:
        import re

        return [item.upper() for item in re.findall(r"\bP\d+\b", text, flags=re.I)]
