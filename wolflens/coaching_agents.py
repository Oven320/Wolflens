from __future__ import annotations

from collections import Counter, defaultdict
import json
import re

from .llm_client import LLMClient
from .schema import (
    BeliefState,
    CandidateStrategy,
    ConflictFrame,
    GameConfig,
    GameEvent,
    GameState,
    PlayerAdvice,
    PlayerMindState,
    PlayerPublicState,
    SpeechAnalysis,
    UserPerspective,
)


class ConflictFrameAgent:
    """Identify the main replay thread, with optional LLM refinement."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.used_llm = False

    def frame(
        self,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        players: list[str],
    ) -> ConflictFrame:
        llm_frame = self._try_llm(events, state, players)
        if llm_frame:
            self.used_llm = True
            return llm_frame
        self.used_llm = False
        return self._fallback(events, state, speech, players)

    def _try_llm(self, events: list[GameEvent], state: GameState, players: list[str]) -> ConflictFrame | None:
        if not self.llm.available:
            return None
        system = (
            "You identify the main conflict in a fictional Werewolf replay. Return JSON only. "
            "Fields: conflict_type, side_a_label, side_b_label, side_a_players, side_b_players, "
            "neutral_players, review_priority_players, explanation, confidence, evidence_ids. "
            "Do not infer hidden roles."
        )
        payload = {"players": players, "claims": state.claims, "votes": state.votes, "events": [event.model_dump() for event in events]}
        raw = self.llm.chat_json(system, json.dumps(payload, ensure_ascii=False), timeout=20)
        if not raw:
            return None
        try:
            return ConflictFrame(**raw)
        except Exception:
            return None

    def _fallback(
        self,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        players: list[str],
    ) -> ConflictFrame:
        claimers = self._claim_pair(state)
        if len(claimers) >= 2:
            a, b = claimers[0], claimers[1]
            pressure_a, pressure_b = self._pressure_groups(events, a, b)
            neutral = [player for player in players if player not in set(pressure_a + pressure_b + [a, b])]
            review = self._review_priority(events, speech, pressure_a + pressure_b)
            evidence = [signal.evidence_id for signal in speech.signals if signal.player_id in {a, b}][:4]
            return ConflictFrame(
                conflict_type="claim_conflict",
                side_a_label=f"{a} 线",
                side_b_label=f"{b} 线",
                side_a_players=list(dict.fromkeys(pressure_a)),
                side_b_players=list(dict.fromkeys(pressure_b)),
                neutral_players=neutral,
                review_priority_players=review,
                explanation=f"当前主线是 {a} 与 {b} 的身份对跳。这里的“{a} 线”指把票或压力打向 {a} 的玩家，“{b} 线”同理，不等于直接判定阵营。",
                confidence=0.82,
                evidence_ids=evidence,
            )

        vote_counts = Counter(target for votes in state.votes.values() for target in votes.values())
        if len(vote_counts) >= 2:
            (a, _), (b, _) = vote_counts.most_common(2)
            pressure_a, pressure_b = self._pressure_groups(events, a, b)
            return ConflictFrame(
                conflict_type="vote_conflict",
                side_a_label=f"{a} 票线",
                side_b_label=f"{b} 票线",
                side_a_players=pressure_a,
                side_b_players=pressure_b,
                neutral_players=[player for player in players if player not in set(pressure_a + pressure_b)],
                review_priority_players=self._review_priority(events, speech, pressure_a + pressure_b),
                explanation=f"当前更像是 {a} 与 {b} 的票型冲突，需要先问清楚每个投票者的第一理由。",
                confidence=0.68,
            )

        return ConflictFrame(
            conflict_type="other",
            side_a_label="主线未成型",
            side_b_label="",
            neutral_players=players,
            explanation="日志里还没有形成稳定对立线，先看谁在推动票型、谁只是在观望。",
            confidence=0.5,
        )

    def _claim_pair(self, state: GameState) -> list[str]:
        for claimers in self._claim_groups(state).values():
            if len(claimers) >= 2:
                return claimers[:2]
        return []

    def _claim_groups(self, state: GameState) -> dict[str, list[str]]:
        groups: dict[str, list[str]] = defaultdict(list)
        for player, roles in state.claims.items():
            for role in roles:
                groups[role].append(player)
        return groups

    def _pressure_groups(self, events: list[GameEvent], a: str, b: str) -> tuple[list[str], list[str]]:
        pressure_a: list[str] = []
        pressure_b: list[str] = []
        for event in events:
            actor = event.actor
            if not actor:
                continue
            text = event.content
            if event.phase == "vote":
                if event.target == a:
                    pressure_a.append(actor)
                elif event.target == b:
                    pressure_b.append(actor)
            if event.phase == "speech":
                if re.search(rf"查杀\s*{re.escape(a)}", text) or (a in text and any(token in text for token in ["强推", "必须投", "必须出", "今天出", "像狼"])):
                    pressure_a.append(actor)
                if re.search(rf"查杀\s*{re.escape(b)}", text) or (b in text and any(token in text for token in ["强推", "必须投", "必须出", "今天出", "像狼"])):
                    pressure_b.append(actor)
        return pressure_a, pressure_b

    def _review_priority(self, events: list[GameEvent], speech: SpeechAnalysis, candidates: list[str]) -> list[str]:
        counts = Counter(candidates)
        for signal in speech.signals:
            if signal.signal_type in {"strong_push", "pressure_move", "perspective_slip", "bandwagoning"}:
                counts[signal.player_id] += 2
        for event in events:
            if event.phase == "vote" and event.actor:
                counts[event.actor] += 1
        return [player for player, _ in counts.most_common(3)]


class StanceInterpreterAgent:
    """Build player-facing public states for the table view."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.used_llm = False

    def interpret(
        self,
        players: list[str],
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        conflict: ConflictFrame,
        config: GameConfig | None = None,
    ) -> list[PlayerPublicState]:
        llm_states = self._try_llm(players, events, state, conflict)
        if llm_states:
            self.used_llm = True
            return llm_states
        self.used_llm = False
        return [self._fallback_player(player, events, state, speech, beliefs, conflict, config) for player in players]

    def _try_llm(self, players: list[str], events: list[GameEvent], state: GameState, conflict: ConflictFrame) -> list[PlayerPublicState] | None:
        if not self.llm.available:
            return None
        system = (
            "Interpret public stances in a fictional Werewolf replay. Return JSON with key players: list. "
            "Each item: player_id, alive_status, stance, action_tags, attention_reason, suggested_question, confidence, evidence_ids. "
            "Use concise Chinese if input is Chinese. Do not infer hidden roles."
        )
        payload = {"players": players, "conflict": conflict.model_dump(), "events": [event.model_dump() for event in events], "state": state.model_dump()}
        raw = self.llm.chat_json(system, json.dumps(payload, ensure_ascii=False), timeout=25)
        if not raw:
            return None
        try:
            return [PlayerPublicState(**item) for item in raw.get("players", [])]
        except Exception:
            return None

    def _fallback_player(
        self,
        player: str,
        events: list[GameEvent],
        state: GameState,
        speech: SpeechAnalysis,
        beliefs: BeliefState,
        conflict: ConflictFrame,
        config: GameConfig | None = None,
    ) -> PlayerPublicState:
        player_events = [event for event in events if event.actor == player]
        signals = [signal for signal in speech.signals if signal.player_id == player]
        tags = self._action_tags(player_events, signals)
        stance = self._stance(player, conflict, tags)
        evidence_ids = [signal.evidence_id for signal in signals[:2]]
        score = beliefs.beliefs.get(player).suspicion_score if player in beliefs.beliefs else 0.5
        reason = self._attention_reason(player, tags, stance, score, player_events, conflict, config)
        question = QuestionGeneratorAgent().fallback_question(player, tags, stance, player_events, conflict, config)
        status = "alive" if player in state.alive_players else ("eliminated" if player in state.dead_players else "unknown")
        return PlayerPublicState(
            player_id=player,
            alive_status=status,
            stance=stance,
            action_tags=tags or ["信息不足"],
            attention_reason=reason,
            suggested_question=question,
            confidence=0.68 if player_events or signals else 0.45,
            evidence_ids=evidence_ids,
        )

    def _action_tags(self, events: list[GameEvent], signals: list) -> list[str]:
        tags: list[str] = []
        signal_map = {
            "claim": "跳身份",
            "seer_claim": "跳预言家",
            "counterclaim": "反跳",
            "checked_wolf_claim": "查杀",
            "strong_push": "强推",
            "pressure_move": "强推",
            "cautious_analysis": "观望",
            "perspective_slip": "视角问题",
            "over-defense": "表水",
            "bandwagoning": "跟票",
        }
        for signal in signals:
            tag = signal_map.get(signal.signal_type)
            if tag:
                tags.append(tag)
        for event in events:
            if event.phase == "vote":
                tags.append("投票")
            if any(token in event.content for token in ["投P", "投 P", "投票", "改票", "弃票"]):
                tags.append("投票")
            if any(token in event.content for token in ["跟", "跟票", "跟着"]):
                tags.append("跟票")
            if any(token in event.content for token in ["绝对不能出", "不能出", "挂死", "强推", "必须出", "必须投"]):
                tags.append("强推")
            if any(token in event.content for token in ["保", "金水"]):
                tags.append("保人")
            if any(token in event.content for token in ["表水", "我不是狼", "别出我", "别盘我"]):
                tags.append("表水")
            if any(token in event.content for token in ["踩", "打", "像狼"]):
                tags.append("攻击")
        return list(dict.fromkeys(tags))

    def _stance(self, player: str, conflict: ConflictFrame, tags: list[str]) -> str:
        if player in conflict.side_a_players:
            return f"偏 {conflict.side_a_label}"
        if player in conflict.side_b_players:
            return f"偏 {conflict.side_b_label}"
        if "观望" in tags:
            return "中立/保留回退空间"
        return "信息不足" if conflict.conflict_type == "other" else "中立/摇摆"

    def _attention_reason(
        self,
        player: str,
        tags: list[str],
        stance: str,
        score: float,
        events: list[GameEvent],
        conflict: ConflictFrame,
        config: GameConfig | None = None,
    ) -> str:
        if "强推" in tags:
            return f"{player} 在 {conflict.side_a_label or conflict.side_b_label or '当前票线'} 上有明显推动，但还要看他说不说得出第一理由。"
        if "跳预言家" in tags or "反跳" in tags:
            detail = "验人链、警徽流" if config and config.has_sheriff else "验人链、后续验人顺序"
            return f"{player} 进入了身份主线，重点看{detail}和出局后解释是否能闭合。"
        if "观望" in tags:
            return f"{player} 的表达更像保留回退空间，暂时不宜只因为没站死边就打成狼面。"
        if "投票" in tags:
            return f"{player} 已经用票型表达态度，需要补一句为什么把票压到这一边。"
        if score >= 0.6:
            return f"{player} 的公共信息有复查价值，但现在还不能写成定罪。"
        return f"{player} 的信息量偏少，先让他交代站边、狼坑和可被验证的理由。"


class QuestionGeneratorAgent:
    """Generate concrete Werewolf-style follow-up questions."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.used_llm = False

    def improve(
        self,
        states: list[PlayerPublicState],
        conflict: ConflictFrame,
        events: list[GameEvent],
        config: GameConfig | None = None,
    ) -> list[PlayerPublicState]:
        llm_states = self._try_llm(states, conflict, events)
        if llm_states:
            self.used_llm = True
            return llm_states
        self.used_llm = False
        if config and not config.has_sheriff:
            for state in states:
                state.suggested_question = state.suggested_question.replace("警徽流", "后续验人顺序")
        return states

    def _try_llm(self, states: list[PlayerPublicState], conflict: ConflictFrame, events: list[GameEvent]) -> list[PlayerPublicState] | None:
        if not self.llm.available:
            return None
        system = (
            "Rewrite suggested_question for each player in natural Chinese Werewolf review style. "
            "Return JSON {players:[...same fields...]}. Questions must be specific and non-repetitive."
        )
        payload = {"conflict": conflict.model_dump(), "players": [state.model_dump() for state in states], "events": [event.model_dump() for event in events]}
        raw = self.llm.chat_json(system, json.dumps(payload, ensure_ascii=False), timeout=25)
        if not raw:
            return None
        try:
            return [PlayerPublicState(**item) for item in raw.get("players", [])]
        except Exception:
            return None

    def fallback_question(
        self,
        player: str,
        tags: list[str],
        stance: str,
        events: list[GameEvent],
        conflict: ConflictFrame,
        config: GameConfig | None = None,
    ) -> str:
        target = self._first_target(events)
        if "强推" in tags:
            return f"{player}，你推 {target or '这张牌'} 的第一理由是什么：身份收益、发言漏洞，还是票型？先说最关键的一条。"
        if "跳预言家" in tags:
            detail = "验人顺序和警徽流" if config and config.has_sheriff else "验人顺序"
            return f"{player}，你的{detail}怎么排？如果你倒牌，场上应该先回头看谁？"
        if "反跳" in tags:
            return f"{player}，你反跳的核心理由是什么？你认为对跳方最不像真预言家的点是哪一个？"
        if "观望" in tags:
            detail = "表水或警徽流" if config and config.has_sheriff else "表水或验人计划"
            return f"{player}，你现在不是不站边，那你需要听到哪一句{detail}才会把票落下去？"
        if "投票" in tags:
            return f"{player}，你这票是认这条逻辑，还是跟着场上压力走？如果要改票，触发条件是什么？"
        return f"{player}，你先给一个最像狼的位置和一个暂时认好的位置，别只说感觉。"

    def _first_target(self, events: list[GameEvent]) -> str:
        for event in reversed(events):
            if event.target:
                return event.target
            match = re.search(r"P\d+", event.content)
            if match:
                return match.group(0)
        return ""


class AdviceWriterAgent:
    """Convert structured states and strategies into coach-like player advice."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.used_llm = False

    def build_advices(
        self,
        players: list[str],
        public_states: list[PlayerPublicState],
        strategies: list[CandidateStrategy],
        minds: dict[str, PlayerMindState],
        user_perspective: UserPerspective | None,
        config: GameConfig | None = None,
    ) -> dict[str, PlayerAdvice]:
        base = self._fallback(players, public_states, strategies, minds, user_perspective, config)
        llm_advices = self._try_llm(base)
        if llm_advices:
            self.used_llm = True
            return llm_advices
        self.used_llm = False
        return base

    def _try_llm(self, advices: dict[str, PlayerAdvice]) -> dict[str, PlayerAdvice] | None:
        if not self.llm.available:
            return None
        system = (
            "Rewrite PlayerAdvice in natural Chinese Werewolf coaching style. Return JSON {advices:{player_id:...}}. "
            "Keep all fields parseable. Avoid absolute accusations."
        )
        raw = self.llm.chat_json(system, json.dumps({"advices": {k: v.model_dump() for k, v in advices.items()}}, ensure_ascii=False), timeout=25)
        if not raw:
            return None
        try:
            return {player: PlayerAdvice(**item) for player, item in raw.get("advices", {}).items()}
        except Exception:
            return None

    def _fallback(
        self,
        players: list[str],
        public_states: list[PlayerPublicState],
        strategies: list[CandidateStrategy],
        minds: dict[str, PlayerMindState],
        user_perspective: UserPerspective | None,
        config: GameConfig | None = None,
    ) -> dict[str, PlayerAdvice]:
        state_by_player = {state.player_id: state for state in public_states}
        advices: dict[str, PlayerAdvice] = {}
        for player in players:
            public = state_by_player.get(player) or PlayerPublicState(player_id=player)
            player_strategies = self._strategies_for(player, public, strategies)
            mind_notes = self._tom_notes(player, minds, public)
            advices[player] = PlayerAdvice(
                player_id=player,
                current_position=self._position(player, public, user_perspective),
                best_next_sentence=self._best_sentence(player, public, user_perspective, config),
                avoid_sentence=self._avoid_sentence(player, public),
                strategies=player_strategies,
                tom_effects=mind_notes,
                confidence=public.confidence,
            )
        advices["我自己"] = self._self_advice(user_perspective, strategies, public_states, minds)
        return advices

    def _strategies_for(self, player: str, public: PlayerPublicState, strategies: list[CandidateStrategy]) -> list[CandidateStrategy]:
        chosen = [strategy for strategy in strategies if player in strategy.target_players]
        if not chosen:
            chosen = strategies[:2]
        if public.action_tags and "强推" in public.action_tags:
            chosen.append(
                CandidateStrategy(
                    action="把强推改成可验证的第一理由",
                    intended_goal="让别人知道你不是只在带票",
                    benefit="减少被打成冲锋或跟风",
                    risk="如果理由补不出来，会更像硬推",
                    speech_template="我先说我认这边的第一理由，不靠感觉带票。",
                    suitable_when="已经明显推动票型",
                    not_suitable_when="时间太短无法解释",
                    target_players=[player],
                    analyzer_source="AdviceWriterAgent",
                )
            )
        return chosen[:3]

    def _position(self, player: str, public: PlayerPublicState, user_perspective: UserPerspective | None) -> str:
        suffix = ""
        if user_perspective and user_perspective.self_player_id == player:
            suffix = " 这是你的视角，注意不要把自己知道的隐藏信息说漏。"
        return f"{player} 现在看起来是“{public.stance}”，动作是：{'、'.join(public.action_tags) or '信息不足'}。{suffix}".strip()

    def _best_sentence(
        self,
        player: str,
        public: PlayerPublicState,
        user_perspective: UserPerspective | None,
        config: GameConfig | None = None,
    ) -> str:
        if "强推" in public.action_tags:
            return f"我不是单纯要出这张牌，我认这边的第一理由是发言/票型里有一个点没闭合；如果他能解释清楚，我会重新评估。"
        if "观望" in public.action_tags:
            return "我不是划水，我现在保留空间是因为两边还有一个关键点没回答；回答完我会给明确票。"
        if "跳预言家" in public.action_tags or "反跳" in public.action_tags:
            detail = "验人链、警徽流" if config and config.has_sheriff else "验人链、后续验人顺序"
            return f"我先把{detail}和我倒牌后的回头看顺序讲清楚，你们可以按这个标准验我。"
        if user_perspective and user_perspective.self_player_id == player and user_perspective.self_camp == "werewolf":
            return "我先只基于公开信息说理由，不拿夜里信息说话，避免视角太重。"
        return "我先给一个能被别人检查的标准：我认谁、怀疑谁，以及什么信息会让我改票。"

    def _avoid_sentence(self, player: str, public: PlayerPublicState) -> str:
        if "强推" in public.action_tags:
            return "“反正我就觉得他是狼。”这句话没有标准，后面翻车时没有回退空间。"
        if "观望" in public.action_tags:
            return "“我都行。”这会像划水，最好说清楚你在等哪条信息。"
        if "跳预言家" in public.action_tags:
            return "“你们信不信随便。”这会丢掉预言家视角的责任感。"
        return "别只说感觉，至少给一个别人能复查的理由。"

    def _tom_notes(self, player: str, minds: dict[str, PlayerMindState], public: PlayerPublicState) -> list[str]:
        low = [mind.player_id for mind in minds.values() if mind.reasoning_level <= 1][:3]
        high = [mind.player_id for mind in minds.values() if mind.reasoning_level >= 2][:3]
        notes = []
        if low:
            notes.append(f"{'、'.join(low)} 这类玩家更吃明确结论，你要先给短结论，再补理由。")
        if high:
            notes.append(f"{'、'.join(high)} 会看你有没有回退空间，说太死容易被盘成冲锋或做身份。")
        if "观望" in public.action_tags:
            notes.append("观望表达要补触发条件，否则激进玩家会把它听成拖票。")
        return notes[:3]

    def _self_advice(
        self,
        user_perspective: UserPerspective | None,
        strategies: list[CandidateStrategy],
        public_states: list[PlayerPublicState],
        minds: dict[str, PlayerMindState],
    ) -> PlayerAdvice:
        player = user_perspective.self_player_id if user_perspective and user_perspective.self_player_id else "我自己"
        camp = user_perspective.self_camp if user_perspective else "public"
        role = user_perspective.self_role if user_perspective else "unknown"
        if camp == "werewolf":
            best = "先按公共信息发言，别用只有夜里才知道的信息解释白天逻辑。"
            avoid = "别为了保队友说得太满，保护痕迹太重会被复查收益链。"
        elif camp == "good":
            best = "先问清楚对跳和票型的第一理由，别因为一个夜死结果直接把话说死。"
            avoid = "别说“这张一定是狼”，证据只够偏狼时说太死反而会给自己上压力。"
        else:
            best = "先把事实、你的判断标准、会让你改票的信息说清楚。"
            avoid = "别只说感觉，也别直接用上帝视角复盘当时选择。"
        return PlayerAdvice(
            player_id="我自己",
            current_position=f"当前按 {camp}/{role} 视角给建议；未知信息会按公共视角处理。",
            best_next_sentence=best,
            avoid_sentence=avoid,
            strategies=strategies[:3],
            tom_effects=self._tom_notes(player, minds, PlayerPublicState(player_id=player)),
            confidence=0.7,
        )


class ConsistencyCriticAgent:
    """Check final user-facing text for contradictions or template smell."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.used_llm = False

    def audit(
        self,
        compact_text: list[str],
        player_states: list[PlayerPublicState],
        advices: dict[str, PlayerAdvice],
    ) -> list[str]:
        notes = self._fallback(compact_text, player_states, advices)
        llm_notes = self._try_llm(compact_text, player_states, advices)
        if llm_notes is not None:
            self.used_llm = True
            return notes + llm_notes
        self.used_llm = False
        return notes

    def _try_llm(self, compact_text: list[str], states: list[PlayerPublicState], advices: dict[str, PlayerAdvice]) -> list[str] | None:
        if not self.llm.available:
            return None
        system = "Check a Werewolf replay report for contradictions, repeated questions, over-accusation, and AI-like wording. Return JSON {notes:[...]}"
        raw = self.llm.chat_json(system, json.dumps({"takeaways": compact_text, "states": [s.model_dump() for s in states], "advices": {k: v.model_dump() for k, v in advices.items()}}, ensure_ascii=False), timeout=20)
        if not raw:
            return None
        return [str(item) for item in raw.get("notes", [])][:5]

    def _fallback(self, compact_text: list[str], states: list[PlayerPublicState], advices: dict[str, PlayerAdvice]) -> list[str]:
        notes: list[str] = []
        joined = "\n".join(compact_text)
        if "可靠性：高" in joined and any(token in joined for token in ["缺口", "缺失", "不完整"]):
            notes.append("可靠性文案存在矛盾：有关键缺口时不应写高。")
        questions = [state.suggested_question for state in states if state.suggested_question]
        if len(questions) >= 3 and len(set(questions)) <= max(1, len(questions) // 2):
            notes.append("建议追问重复度偏高，需要按玩家行为重写。")
        if any("一定是狼" in text or "定狼" in text for text in joined.splitlines()):
            notes.append("注意把定罪语言降级为复查优先级或偏狼。")
        if any("优先、基于、策略" in advice.best_next_sentence for advice in advices.values()):
            notes.append("建议文案仍偏报告腔，可以改成更自然的狼人杀话术。")
        return notes
