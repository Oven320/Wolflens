from __future__ import annotations

import json
import re

from .llm_client import LLMClient
from .schema import GameEvent, SocialSignal, SpeechAnalysis


class SpeechAnalystAgent:
    """Detect social deduction signals in speeches, with optional LLM enrichment."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()

    def analyze(self, events: list[GameEvent]) -> SpeechAnalysis:
        speech_events = [event for event in events if event.phase == "speech" and event.actor]
        llm_result = self._try_llm(speech_events)
        if llm_result:
            return llm_result
        return self._fallback(speech_events)

    def _try_llm(self, speech_events: list[GameEvent]) -> SpeechAnalysis | None:
        if not self.llm.available or not speech_events:
            return None
        system = (
            "You analyze fictional social deduction game logs. Return JSON only with a 'signals' list. "
            "Each signal needs signal_type, player_id, description, confidence, evidence_id, event_id. "
            "Allowed types: claim, counterclaim, contradiction, over-defense, bandwagoning, "
            "perspective_slip, pressure_move."
        )
        user = json.dumps([event.model_dump() for event in speech_events], ensure_ascii=False)
        raw = self.llm.chat_json(system, user)
        if not raw:
            return None
        signals: list[SocialSignal] = []
        for idx, item in enumerate(raw.get("signals", []), start=1):
            try:
                event_id = item.get("event_id") or item.get("evidence_id") or f"LLM{idx}"
                item.setdefault("evidence_id", f"S-{event_id}-{idx}")
                signals.append(SocialSignal(**item))
            except Exception:
                continue
        return SpeechAnalysis(signals=signals, used_llm=True, notes=["LLM speech analysis enabled."])

    def _fallback(self, speech_events: list[GameEvent]) -> SpeechAnalysis:
        signals: list[SocialSignal] = []
        claims_by_role: dict[str, list[GameEvent]] = {}
        for event in speech_events:
            content = event.content
            actor = event.actor or "unknown"
            lowered = content.lower()
            negated_counterclaim = any(token in content for token in ["没有反跳", "不反跳", "未反跳"])
            is_claim = (not negated_counterclaim) and re.search(r"我是|跳预言家|反跳|claim(?:ed)?\s+seer|counterclaim(?:ed)?\s+seer|i am", lowered, re.I) is not None
            self._add_if(signals, event, actor, "claim", is_claim, "该发言包含身份声明或跳身份动作。", 0.66)
            self._add_if(signals, event, actor, "seer_claim", is_claim and ("预言家" in content or "seer" in lowered or "反跳" in content), "该发言涉及预言家身份声明。", 0.72)
            self._add_if(
                signals,
                event,
                actor,
                "checked_wolf_claim",
                "查杀" in content or "was a wolf" in lowered or "is a wolf" in lowered,
                "该发言声称某玩家为狼人/查杀目标，是查验链证据，不等同于普通强推。",
                0.74,
            )
            role = self._claimed_role(content)
            if role and is_claim:
                claims_by_role.setdefault(role, []).append(event)
            self._add_if(
                signals,
                event,
                actor,
                "strong_push",
                any(token in content for token in ["必须投", "今天出", "强推"]) or "must vote" in lowered or "strongly pushed" in lowered,
                "该发言明显推动投票或施压某个目标。",
                0.7,
            )
            self._add_if(
                signals,
                event,
                actor,
                "cautious_analysis",
                any(token in content for token in ["先不要急", "都要听", "不要急", "先听"]) or "should be heard" in lowered,
                "该发言倾向于谨慎听取双方信息，不应单独视为高嫌疑。",
                0.64,
            )
            self._add_if(
                signals,
                event,
                actor,
                "over-defense",
                any(token in content for token in ["我绝对不是", "别盘我", "为什么一直打我", "hard defend"]),
                "该发言有较强自我防御色彩。",
                0.58,
            )
            self._add_if(
                signals,
                event,
                actor,
                "perspective_slip",
                any(token in content for token in ["我们狼", "你们好人", "they know I am good"]),
                "该发言可能暴露阵营视角，但第一版只作弱信号。",
                0.55,
            )
            self._add_if(
                signals,
                event,
                actor,
                "contradiction",
                any(token in content for token in ["刚才说错", "我改口", "其实不是", "contradict"]),
                "该发言包含改口或自我修正，需要结合上下文复盘。",
                0.6,
            )

        for role, events in claims_by_role.items():
            if len(events) > 1:
                for event in events:
                    signals.append(
                        SocialSignal(
                            signal_type="counterclaim",
                            player_id=event.actor or "unknown",
                            description=f"多人声明 {role}，形成对跳/冲突。",
                            confidence=0.82,
                            evidence_id=f"S-{event.event_id}-counterclaim",
                            event_id=event.event_id,
                        )
                    )
        return SpeechAnalysis(
            signals=signals,
            used_llm=False,
            notes=["No OPENAI_API_KEY detected or LLM call failed; used rule-based speech analysis fallback."],
        )

    def _claimed_role(self, content: str) -> str | None:
        mapping = {
            "seer": ["预言家", "seer", "反跳"],
            "witch": ["女巫", "witch"],
            "guard": ["守卫", "guard"],
            "villager": ["平民", "villager"],
        }
        for role, tokens in mapping.items():
            if any(token in content.lower() for token in tokens):
                return role
        return None

    def _add_if(
        self,
        signals: list[SocialSignal],
        event: GameEvent,
        actor: str,
        signal_type: str,
        condition: bool,
        description: str,
        confidence: float,
    ) -> None:
        if condition:
            signals.append(
                SocialSignal(
                    signal_type=signal_type,
                    player_id=actor,
                    description=description,
                    confidence=confidence,
                    evidence_id=f"S-{event.event_id}-{signal_type}",
                    event_id=event.event_id,
                )
            )
