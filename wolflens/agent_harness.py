from __future__ import annotations

import os
import re
import uuid
from copy import deepcopy
from typing import Any

from .agents.alignment_agent import AlignmentAgent
from .agents.reasoning_agent import ReasoningAgent
from .agents.preference_retriever import PreferenceRetriever
from .feedback_store import stable_game_id
from .schema import EvidenceCard, GameConfig, GameEvent, GameState


class AgentHarness:
    """Controlled dual-agent harness, not an autonomous research loop."""

    def __init__(
        self,
        reasoning_agent: ReasoningAgent | None = None,
        alignment_agent: AlignmentAgent | None = None,
    ) -> None:
        self.reasoning_agent = reasoning_agent or ReasoningAgent()
        self.alignment_agent = alignment_agent or AlignmentAgent()
        self.preference_retriever = PreferenceRetriever()

    def run(
        self,
        *,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        evidence_store: dict[str, EvidenceCard],
        styled_outputs: dict[str, Any],
        language: str = "zh",
        style_hints: list[str] | None = None,
    ):
        from .agents.review_agent import ReviewAgentOutput

        player_contexts = self._build_player_contexts(config, events, state, evidence_store)
        styled_outputs = self._apply_player_contexts_to_outputs(styled_outputs, player_contexts)
        trace = {
            "run_id": f"review-{uuid.uuid4().hex[:12]}",
            "game_id": stable_game_id(config, events),
            "llm_enabled": self.alignment_agent.llm.available,
            "model": self.alignment_agent.llm.status().get("model") or "",
            "provider": self.alignment_agent.llm.status().get("provider") or "",
            "reasoning_model": self.reasoning_agent.model,
            "alignment_model": self.alignment_agent.model,
            "reasoning_configured": self._reasoning_enabled(),
            "reasoning_used": False,
            "alignment_used": False,
            "style_critic_used": False,
            "deepseek_called": False,
            "fallback_used": False,
            "fallback_reason": "",
            "error_type": "",
            "latency_ms": None,
            "token_usage": {},
            "style_hints": [],
            "card_ids_used": [],
            "warnings": [],
            "tool_steps": [],
        }
        if not self.alignment_agent.llm.available:
            trace["fallback_used"] = True
            trace["fallback_reason"] = "no_api_key"
            trace["error_type"] = "no_api_key"
            trace["warnings"].append("LLM unavailable; kept local StyleRealizer outputs.")
            return ReviewAgentOutput(styled_outputs=styled_outputs, structured_claims=None, trace=trace)

        if self._reasoning_enabled():
            claims = self.reasoning_agent.run(
                config=config,
                events=events,
                state=state,
                evidence_store=evidence_store,
                player_contexts=player_contexts,
                language=language,
            )
            reasoning_call = self.reasoning_agent.llm.last_call_info
            trace["deepseek_called"] = bool(trace.get("deepseek_called") or reasoning_call.get("called"))
            if not claims:
                trace["fallback_used"] = True
                trace["fallback_reason"] = reasoning_call.get("error_type") or "reasoning_json_invalid"
                trace["error_type"] = trace["fallback_reason"]
                trace["latency_ms"] = reasoning_call.get("latency_ms")
                trace["token_usage"] = reasoning_call.get("token_usage") or {}
                trace["tool_steps"].append(
                    {
                        "step_name": "ReasoningAgent",
                        "input_summary": "structured visible events + evidence",
                        "output_summary": "invalid or empty",
                        "status": "fallback",
                        "warnings": [trace["fallback_reason"]],
                        "call": reasoning_call,
                    }
                )
                trace["warnings"].append("ReasoningAgent returned invalid JSON or request failed; kept local outputs.")
                return ReviewAgentOutput(styled_outputs=styled_outputs, structured_claims=None, trace=trace)
            trace["reasoning_used"] = True
            trace["tool_steps"].append(
                {
                    "step_name": "ReasoningAgent",
                    "input_summary": f"{len(events)} events, {len(evidence_store)} evidence cards",
                    "output_summary": f"{len(claims.get('player_claims', []))} player claims",
                    "status": "ok",
                    "warnings": claims.get("warnings", []),
                    "call": reasoning_call,
                }
            )
        else:
            claims = self._local_structured_claims(styled_outputs, evidence_store, player_contexts)
            trace["tool_steps"].append(
                {
                    "step_name": "ReasoningAgent",
                    "input_summary": "skipped by configuration",
                    "output_summary": "local structured claims derived from StyleRealizer output",
                    "status": "skipped",
                    "warnings": [],
                }
            )

        preference_cards = self._retrieve_preference_cards(player_contexts)
        hints = self._style_hints(style_hints, preference_cards)
        trace["style_hints"] = hints
        trace["card_ids_used"] = [str(card.get("card_id") or card.get("preference_id")) for card in preference_cards]
        aligned = self.alignment_agent.run(
            structured_claims=claims,
            styled_outputs=styled_outputs,
            players=config.players,
            evidence_ids=set(evidence_store),
            player_contexts=player_contexts,
            style_hints=hints,
            language=language,
        )
        call = self.alignment_agent.llm.last_call_info
        trace["deepseek_called"] = bool(trace.get("deepseek_called") or call.get("called"))
        if not aligned:
            trace["fallback_used"] = True
            trace["fallback_reason"] = call.get("error_type") or "alignment_json_invalid"
            trace["error_type"] = trace["fallback_reason"]
            trace["latency_ms"] = call.get("latency_ms")
            trace["token_usage"] = call.get("token_usage") or {}
            trace["tool_steps"].append(
                {
                    "step_name": "AlignmentAgent",
                    "input_summary": "claims + style hints",
                    "output_summary": "invalid or empty",
                    "status": "fallback",
                    "warnings": [trace["fallback_reason"]],
                    "call": call,
                }
            )
            trace["warnings"].append("AlignmentAgent returned invalid JSON; kept local outputs.")
            return ReviewAgentOutput(styled_outputs=styled_outputs, structured_claims=claims, trace=trace)

        trace["alignment_used"] = True
        trace["style_critic_used"] = bool(aligned.get("_style_critic"))
        trace["latency_ms"] = call.get("latency_ms")
        trace["token_usage"] = call.get("token_usage") or {}
        trace["tool_steps"].append(
            {
                "step_name": "AlignmentAgent",
                "input_summary": f"{len(hints)} style hints",
                "output_summary": "natural suggestions patched",
                "status": "ok",
                "warnings": aligned.get("_alignment_warnings", []),
                "call": call,
                "style_critic": aligned.get("_style_critic", {}),
            }
        )
        aligned["_agent_trace"] = trace
        aligned["_structured_claims"] = claims
        return ReviewAgentOutput(styled_outputs=aligned, structured_claims=claims, trace=trace)

    def _retrieve_preference_cards(self, player_contexts: dict[str, dict[str, Any]] | None) -> list[dict[str, Any]]:
        cards: list[dict[str, Any]] = []
        seen: set[str] = set()
        for context in (player_contexts or {}).values():
            try:
                found = self.preference_retriever.retrieve(player_context=context, target_type="personal_advice", limit=3)
            except Exception:
                found = []
            for card in found:
                card_id = str(card.get("card_id") or card.get("preference_id") or "")
                if card_id and card_id not in seen:
                    seen.add(card_id)
                    cards.append(card)
                if len(cards) >= 3:
                    return cards
        return cards[:3]

    def _style_hints(self, explicit: list[str] | None, preference_cards: list[dict[str, Any]] | None = None) -> list[str]:
        hints = list(explicit or [])
        preference_hints: list[str] = []
        for rule in preference_cards or []:
            pr = rule.get("preference_rule") or {}
            avoid = "；".join((pr.get("avoid") or rule.get("avoid_patterns", []))[:2])
            prefer = "；".join((pr.get("prefer") or rule.get("prefer_patterns", []))[:2])
            focus = rule.get("focus_type") or "generic_review"
            preference_hints.append(f"ERPM[{rule.get('card_id') or rule.get('preference_id')}/{focus}]：避免 {avoid}；更偏好 {prefer}。")
        hints.extend(preference_hints[:3])
        return list(dict.fromkeys(hints))[:5]

    def _reasoning_enabled(self) -> bool:
        return os.getenv("WOLFLENS_ENABLE_REASONING_AGENT", "").strip().lower() in {"1", "true", "yes", "on"}

    def _local_structured_claims(
        self,
        styled_outputs: dict[str, Any],
        evidence_store: dict[str, EvidenceCard],
        player_contexts: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        evidence_ids = list(evidence_store)[:5]
        player_claims = []
        for player, item in (styled_outputs.get("players") or {}).items():
            if not isinstance(item, dict):
                continue
            context = player_contexts.get(player, {})
            text = str(item.get("natural_text") or " ".join(item.get("short_chain", [])))
            player_claims.append(
                {
                    "player": player,
                    "focus_type": context.get("focus_type") or "generic_review",
                    "claim": text[:180],
                    "evidence_ids": (context.get("evidence_ids") or evidence_ids)[:4],
                    "counter_evidence_ids": (context.get("counter_evidence_ids") or [])[:4],
                    "uncertainty": "medium",
                    "risk_level": "medium",
                    "suggested_questions": [context.get("unresolved_question")] if context.get("unresolved_question") else [],
                    "player_context": context,
                }
            )
        return {
            "player_claims": player_claims,
            "team_claims": [],
            "summary_claim": {
                "main_line": str((styled_outputs.get("recap") or {}).get("natural_text") or "")[:220],
                "evidence_ids": evidence_ids[:3],
                "uncertainty": "medium",
            },
            "warnings": ["ReasoningAgent skipped; using local structured claims."],
        }

    def _build_player_contexts(
        self,
        config: GameConfig,
        events: list[GameEvent],
        state: GameState,
        evidence_store: dict[str, EvidenceCard],
    ) -> dict[str, dict[str, Any]]:
        contexts: dict[str, dict[str, Any]] = {}
        event_by_id = {event.event_id: event for event in events}
        for player in config.players:
            key_speeches: list[dict[str, str]] = []
            vote_actions: list[dict[str, str]] = []
            received_votes: list[dict[str, str]] = []
            claims: list[dict[str, str]] = []
            pressure_events: list[dict[str, str]] = []
            public_results_related: list[dict[str, str]] = []
            conflicts: set[str] = set()
            alignment_shifts: list[str] = []
            evidence_ids: list[str] = []
            counter_evidence_ids: list[str] = []

            for event in events:
                actor = event.actor or ""
                target = event.target or ""
                content = event.content or ""
                phase = event.phase or ""
                related = actor == player or target == player or self._mentions_player(content, player)
                if actor == player and self._is_speech_event(event):
                    key_speeches.append(self._event_brief(event))
                    if self._is_identity_claim_content(content) or self._contains_any(content, ["表水", "站边", "归票", "反打", "自保"]):
                        claims.append(self._event_brief(event))
                    if self._contains_any(content, ["不站边", "暂不站边", "改票", "回头", "重新", "倒钩"]):
                        alignment_shifts.append(f"{event.event_id}: {self._clip(content, 44)}")
                if actor == player and self._is_vote_event(event):
                    vote_actions.append(self._event_brief(event))
                    if target:
                        conflicts.add(target)
                if target == player and self._is_vote_event(event):
                    received_votes.append(self._event_brief(event))
                    if actor:
                        conflicts.add(actor)
                if related and self._contains_any(content, ["质疑", "怀疑", "强推", "打", "抗推", "查杀", "票", "归票", "冲票"]):
                    pressure_events.append(self._event_brief(event))
                    if actor and actor != player:
                        conflicts.add(actor)
                    if target and target != player:
                        conflicts.add(target)
                if related and (self._is_result_event(event) or self._contains_any(content, ["放逐", "被投出", "最高票", "夜死", "死亡", "出局"])):
                    public_results_related.append(self._event_brief(event))

            for evidence_id, card in evidence_store.items():
                source_event = event_by_id.get(card.source_event_id)
                related = (
                    player in card.affected_players
                    or (source_event is not None and (source_event.actor == player or source_event.target == player or self._mentions_player(source_event.content, player)))
                )
                if related:
                    evidence_ids.append(evidence_id)
                    counter_evidence_ids.extend([item for item in card.weakens if item in evidence_store])

            alive_status = self._alive_status(player, state, events)
            context = {
                "player_id": player,
                "player_name": player,
                "alive_status": alive_status,
                "key_speeches": key_speeches[:5],
                "vote_actions": vote_actions[:5],
                "received_votes": received_votes[:5],
                "claims": claims[:5],
                "pressure_events": pressure_events[:5],
                "alignment_shifts": alignment_shifts[:4],
                "conflicts": sorted(p for p in conflicts if p and p != player)[:6],
                "public_results_related": public_results_related[:5],
                "evidence_ids": list(dict.fromkeys(evidence_ids))[:8],
                "counter_evidence_ids": list(dict.fromkeys(counter_evidence_ids))[:6],
            }
            context["focus_type"] = self._focus_type(context)
            context["unresolved_question"] = self._unresolved_question(context)
            contexts[player] = context
        return contexts

    def _apply_player_contexts_to_outputs(
        self,
        styled_outputs: dict[str, Any],
        player_contexts: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        patched = deepcopy(styled_outputs or {})
        players = dict(patched.get("players") or {})
        for player, context in player_contexts.items():
            item = dict(players.get(player) or {})
            local = self._local_player_style(player, context)
            item.update(
                {
                    "natural_text": local["natural_text"],
                    "copyable_script": local["copyable_script"],
                    "short_chain": local["short_chain"],
                    "detail_steps": local["detail_steps"],
                    "focus_type": context["focus_type"],
                    "player_context": context,
                    "evidence_ids": context.get("evidence_ids", item.get("evidence_ids", [])),
                    "counter_evidence_ids": context.get("counter_evidence_ids", []),
                }
            )
            players[player] = item
        patched["players"] = players
        return patched

    def _local_player_style(self, player: str, context: dict[str, Any]) -> dict[str, Any]:
        focus = context.get("focus_type") or "generic_review"
        speech = self._first_text(context.get("key_speeches"))
        vote = self._first_text(context.get("vote_actions"))
        received = self._first_text(context.get("received_votes"))
        result = self._first_text(context.get("public_results_related"))
        question = context.get("unresolved_question") or f"{player} 这轮先补一条可被别人检查的理由。"
        if focus == "low_information":
            phenomenon = f"{player} 发言/行动信息不足，先作为信息不足观察位"
            analysis = "本局可见的直接发言、落票或被质疑记录不够，不适合硬套站边太快的模板"
            advice = f"后面只问一个点：{question}"
            natural = f"{player} 先作为信息不足观察位。现在不是他像不像狼的问题，而是有效信息太少。下一轮让他补清楚自己认哪条主线、会跟哪张票；补不出来，再把他往抗推位里放。"
        elif focus == "night_death_info":
            phenomenon = f"{player} 已经倒牌，重点回看生前留下的信息"
            analysis = f"公开结果是“{result or '夜间死亡'}”，但不能只拿刀口倒推身份"
            advice = f"先看他生前哪句或哪票还能被场上继承：{speech or vote or question}"
            natural = f"{player} 已经倒牌，复盘别只盯刀口。先回看他生前最后能留下来的东西：{speech or vote or '有没有明确站边和验人安排'}。如果这条信息没说透，场上后面很容易各取一段来带方向。"
        elif focus == "public_result_exit":
            phenomenon = f"{player} 是公开结果里的出局位"
            analysis = f"相关结果是“{result or received or '被放逐/出局'}”，要分清是表水差还是票型被推起来"
            advice = f"复盘时先拆谁先起票、谁补票、谁最后收票：{question}"
            natural = f"{player} 这轮已经出局，复盘重点不是简单说他活该不活该。先拆清楚谁先把票推到他身上、谁中段补票、谁最后收票；如果只说表水差，就会漏掉真正推动轮次的人。"
        elif focus == "identity_claim_conflict":
            phenomenon = f"{player} 站在身份声明主线上"
            analysis = f"关键发言是“{speech or self._first_text(context.get('claims'))}”，这类信息要和后续落票连起来"
            advice = f"下一轮让他补完整身份链和验人/站边顺序：{question}"
            natural = f"{player} 的重点在身份链，不是单纯态度强不强。{speech or '他已经卷进身份冲突里'}。下一轮要让他把验人顺序、站边理由和如果自己倒牌后该先回看的位置讲清楚。"
        elif focus == "speech_vote_gap":
            phenomenon = f"{player} 的发言和落票之间少一段解释"
            analysis = f"他说过“{speech or '有过发言'}”，但落票记录是“{vote or '已有投票'}”"
            advice = f"让他补：为什么这一票比另一个焦点位更急"
            natural = f"{player} 现在最需要补的不是态度，而是发言和落票之间那一步。前面他说的是“{speech or '有自己的判断'}”，最后票却落成“{vote or '当前这一票'}”。下一轮先让他解释这一步怎么连上的。"
        elif focus == "late_follow_vote":
            phenomenon = f"{player} 的投票更像跟着票型往前走"
            analysis = f"目前能看到的主要动作是“{vote or received}”，独立理由不够清楚"
            advice = "让他先报第一理由，再说什么信息会让他改票"
            natural = f"{player} 这张牌先别直接打死，但要听他有没有独立标准。现在看得到动作：“{vote or '跟进票型'}”，看不清他为什么这样落票。下一轮让他先说第一理由，别只说跟场上多数。"
        elif focus == "pressure_response":
            phenomenon = f"{player} 正在压力位，需要看回应质量"
            analysis = f"压力来源包括“{received or self._first_text(context.get('pressure_events'))}”"
            advice = "让他用狼坑、好人坑和最关键一票来表水"
            natural = f"{player} 现在更像压力位。重点不是马上定他身份，而是看他怎么接这波压力。让他别只喊冤，先报狼坑、好人坑，再解释哪一票最影响他的判断。"
        elif focus == "counter_push":
            phenomenon = f"{player} 在主动推票或带方向"
            analysis = f"关键发言是“{speech or self._first_text(context.get('pressure_events'))}”，但需要拆清第一理由"
            advice = f"让他先说明推这边的依据：身份收益、发言漏洞，还是票型"
            natural = f"{player} 这一轮是在主动带方向。先别因为他说得果断就跟票，重点听他推这边的第一理由。是认身份链，还是抓发言漏洞，还是只顺着票型走？说不清楚，才把他放进重点复查位。"
        else:
            phenomenon = f"{player} 需要补清楚自己在主线里的位置"
            analysis = speech or vote or received or "当前信息还不够集中"
            advice = question
            natural = f"{player} 这里先按待复查处理。能看到的点是“{analysis}”，但还没形成完整链条。下一轮别让他泛泛聊感觉，直接让他回答：{question}"
        return {
            "short_chain": [phenomenon, analysis, advice],
            "natural_text": natural,
            "copyable_script": f"你可以直接这样说：{question}",
            "detail_steps": [
                {"label": "现象", "text": phenomenon},
                {"label": "分析", "text": analysis},
                {"label": "建议", "text": advice},
            ],
        }

    def _focus_type(self, context: dict[str, Any]) -> str:
        text = " ".join(
            self._first_text(context.get(key), all_items=True)
            for key in ("key_speeches", "vote_actions", "received_votes", "claims", "pressure_events", "public_results_related")
        )
        if context["claims"] and self._contains_any(self._first_text(context.get("claims"), all_items=True), ["跳预言家", "预言家", "查杀", "金水", "银水", "拍身份", "表水", "站边", "归票", "反打", "自保"]):
            return "identity_claim_conflict"
        if context["alive_status"] == "night_killed":
            return "night_death_info"
        if context["alive_status"] == "exiled":
            return "public_result_exit"
        if context["vote_actions"] and context["key_speeches"]:
            return "speech_vote_gap"
        if context["vote_actions"] and not context["key_speeches"]:
            return "late_follow_vote"
        if self._contains_any(text, ["强推", "必须投", "归票", "冲票", "带节奏"]):
            return "counter_push"
        if context["received_votes"] or context["pressure_events"]:
            return "pressure_response"
        if context["key_speeches"] or context["evidence_ids"]:
            return "generic_review"
        return "low_information"

    def _unresolved_question(self, context: dict[str, Any]) -> str:
        player = context["player_id"]
        focus = context.get("focus_type")
        if focus == "identity_claim_conflict":
            return f"{player}，你认这条身份链的第一理由是什么？如果后面有人反跳，你先看验人、发言还是票型？"
        if focus == "speech_vote_gap":
            return f"{player}，你前面的发言和最后落票中间差哪一步？为什么这票比另一个焦点位更急？"
        if focus == "late_follow_vote":
            return f"{player}，这票是你自己的判断，还是跟场上多数？哪个证据会让你改票？"
        if focus == "pressure_response":
            return f"{player}，你先报狼坑和好人坑，再说哪一票最像在推你。"
        if focus == "counter_push":
            return f"{player}，你推这边的第一理由是哪一个？身份收益、发言漏洞，还是票型？"
        if focus == "night_death_info":
            return f"复盘 {player} 时，先看他生前最后一条明确站边或投票还能不能被继承。"
        if focus == "public_result_exit":
            return f"复盘 {player} 出局时，先拆谁先推、谁补票、谁最后收票。"
        if focus == "low_information":
            return f"{player}，你现在认哪条主线？下一票准备压谁，为什么？"
        return f"{player}，你这轮最关键的判断标准是什么？"

    def _alive_status(self, player: str, state: GameState, events: list[GameEvent]) -> str:
        if player not in state.dead_players:
            return "alive" if player in state.alive_players else "unknown"
        relevant = [event for event in events if event.target == player or self._mentions_player(event.content, player)]
        text = " ".join(event.content for event in relevant[-3:])
        phase = " ".join(event.phase for event in relevant[-3:]).lower()
        if "night" in phase or self._contains_any(text, ["夜死", "夜间", "死亡"]):
            return "night_killed"
        if self._contains_any(text, ["放逐", "投出", "出局", "最高票"]):
            return "exiled"
        return "exiled"

    def _event_brief(self, event: GameEvent) -> dict[str, str]:
        return {
            "event_id": event.event_id,
            "phase": event.phase,
            "actor": event.actor or "",
            "target": event.target or "",
            "text": self._clip(event.content, 90),
        }

    def _is_speech_event(self, event: GameEvent) -> bool:
        text = f"{event.phase} {event.content}".lower()
        return "speech" in text or "发言" in text or "说" in text

    def _is_vote_event(self, event: GameEvent) -> bool:
        text = f"{event.phase} {event.content}".lower()
        return "vote" in text or "投票" in text or "投给" in text or "票" in text and bool(event.target)

    def _is_result_event(self, event: GameEvent) -> bool:
        text = f"{event.phase} {event.content}".lower()
        return any(token in text for token in ["result", "death", "exile", "公开结果", "放逐", "死亡", "出局"])

    def _is_identity_claim_content(self, content: str) -> bool:
        text = content or ""
        return bool(
            re.search(r"(我是|我也|我跳|自称|声称).{0,8}(预言家|女巫|猎人|守卫|神|民|狼)", text)
            or re.search(r"(昨晚|我查|查验|验了).{0,12}(查杀|金水|银水)", text)
            or re.search(r"(查杀|金水|银水)\s*P\d+", text)
        )

    def _mentions_player(self, text: str, player: str) -> bool:
        return bool(re.search(rf"(?<![A-Za-z0-9_]){re.escape(player)}(?!\d)", text or "", re.I))

    def _contains_any(self, text: str, needles: list[str]) -> bool:
        return any(needle in (text or "") for needle in needles)

    def _first_text(self, items: Any, all_items: bool = False) -> str:
        if not items:
            return ""
        if isinstance(items, list):
            texts = []
            for item in items:
                if isinstance(item, dict):
                    texts.append(str(item.get("text") or item.get("content") or ""))
                else:
                    texts.append(str(item))
            return " ".join(texts) if all_items else self._clip(texts[0], 70)
        return self._clip(str(items), 70)

    def _clip(self, text: str, limit: int) -> str:
        text = re.sub(r"\s+", " ", str(text or "")).strip()
        return text[:limit] + ("…" if len(text) > limit else "")
