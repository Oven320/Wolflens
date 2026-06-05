from __future__ import annotations

import re
from typing import Any

from .player_profile import build_player_profile, summarize_player_profile
from .schema import GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis


WEREWOLF_TERMS = {
    "claims": ["跳预言家", "反跳", "悍跳", "退水", "拍身份", "藏身份"],
    "votes": ["站边", "归票", "分票", "冲票", "抗推", "带节奏", "倒钩", "垫飞"],
    "roles": ["查验", "刀口", "银水", "金水", "毒口", "守人", "开枪"],
    "coach": [
        "先别急着打死",
        "这个点要追问",
        "让他补一层逻辑",
        "拆清楚谁先投、谁补票、谁收票",
        "如果解释不出来，再考虑进抗推位",
        "这个位置不像铁狼，但不能直接放掉",
    ],
}


class StyleRealizer:
    """Turn structured replay outputs into concise Werewolf table talk.

    This is a deterministic local-first expression layer. It does not change
    beliefs or game facts. The intermediate plan stays inspectable so future
    expert annotations can improve phrasing without rewriting the pipeline.
    """

    def humanize_player_advice(
        self,
        advice: PlayerAdvice | dict[str, Any],
        context: dict[str, Any] | None = None,
        style: str = "natural",
    ) -> dict[str, Any]:
        data = self._as_dict(advice)
        context = context or {}
        target = str(data.get("player_id") or context.get("target") or "这个位置")
        tags = self._tokens(data, context)
        stance = str(context.get("stance") or data.get("current_position") or "")

        plan = self._player_plan(target, tags, stance, context)
        plan = self._attach_player_evidence(target, plan, context)
        natural = self._realize_player_plan(plan, style)
        script = self._player_script(plan)
        return {
            "title": plan.get("title", "下一轮怎么说"),
            "short_chain": [plan["phenomenon"], plan["analysis"], plan["next_action"]],
            "natural_text": natural,
            "detail_steps": [
                {"label": "现象", "text": plan["phenomenon"]},
                {"label": "分析", "text": plan["analysis"]},
                {"label": "建议", "text": plan["next_action"]},
            ],
            "copyable_script": f"你可以直接这样说：{script}",
            "plan": plan,
        }

    def humanize_faction_advice(
        self,
        good_advice: GoodSideAdvice | dict[str, Any] | None = None,
        wolf_advice: WerewolfStrategyAnalysis | dict[str, Any] | None = None,
        perspective: str = "good",
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        context = context or {}
        good = self._as_dict(good_advice)
        wolf = self._as_dict(wolf_advice)
        target = str(context.get("target") or self._first_player(good) or "焦点位")
        main_conflict = str(context.get("main_conflict") or "白天票型")
        rule_line = self._rule_line(context)

        if perspective == "wolf":
            wolf_action = self._first_action(wolf.get("wolf_strategy_options")) or "顺着公开分歧拆散好人票型，同时避免狼队动作过于整齐"
            plan = {
                "target": target,
                "claim": "别把狼队动作做得太整齐",
                "evidence": ["白天推票", "站边节奏", "队友关系"],
                "uncertainty": "场上有人会盘倒钩，也有人只看谁在冲票",
                "phenomenon": f"当前局势围绕 {main_conflict}",
                "analysis": f"{rule_line}狼队可以利用公开分歧制造错位，但连续保人或一起冲票会露出组织性",
                "next_action": wolf_action,
            }
            natural = (
                f"{rule_line}狼队可以利用当前的 {main_conflict} 制造错位。别为了保队友把话说满，也别几个人一起冲票。"
                f"本轮可考虑：{wolf_action}。发言只用白天能看到的信息，给自己留回头路。"
            )
            script = "我先按公开信息聊，这张牌我暂时不站死。先听他把表水和票型解释完。"
        elif perspective == "reviewer":
            plan = {
                "target": target,
                "claim": "复盘时先拆白天票型",
                "evidence": ["身份声明", "归票过程", "刀口收益"],
                "uncertainty": "夜死会影响判断，但不能反过来替代白天逻辑",
                "phenomenon": "结果容易盖住过程",
                "analysis": f"{rule_line}大家会被出局和刀口带着走",
                "next_action": "分开看跳身份、票型和夜晚收益",
            }
            natural = (
                "复盘别只看最后谁倒牌。先把白天谁在归票、谁在跟票、谁一直留回退空间拆开。"
                "再看刀口帮谁做高了身份。"
            )
            script = "这局先不拿结果倒推。我们先盘白天票型，再看夜里谁从刀口里获利。"
        else:
            plan = {
                "target": target,
                "claim": "先让焦点位补逻辑，再考虑归票",
                "evidence": ["对跳", "站边", "票型"],
                "uncertainty": "强推可能是狼队带节奏，也可能是好人着急站边",
                "phenomenon": "场上有对跳和推票压力",
                "analysis": f"{rule_line}只听谁声音大容易被带节奏",
                "next_action": f"先问 {target} 的第一理由，再拆谁先投、谁补票、谁收票",
            }
            natural = (
                f"好人这轮先别急着把 {target} 打死。让焦点位把站边的第一理由说清楚，"
                "再看谁在归票、谁只是跟票。解释不出来，再考虑放进抗推位。"
            )
            script = f"{target}，你把这轮站边摊开说：认的是身份，抓的是发言漏洞，还是哪一票最不对？别只说感觉。"

        return {
            "title": {"good": "好人这轮怎么打", "wolf": "狼队复盘提醒", "reviewer": "整局怎么复盘"}.get(perspective, "阵营建议"),
            "perspective": perspective,
            "short_chain": [plan["phenomenon"], plan["analysis"], plan["next_action"]],
            "natural_text": natural,
            "detail_steps": [
                {"label": "现象", "text": plan["phenomenon"]},
                {"label": "分析", "text": plan["analysis"]},
                {"label": "建议", "text": plan["next_action"]},
            ],
            "copyable_script": f"你可以直接这样说：{script}",
            "plan": plan,
            "source_summary": {"good": good, "wolf": wolf},
        }

    def humanize_recap(
        self,
        summary: Any = None,
        context: dict[str, Any] | None = None,
        style: str = "natural",
    ) -> dict[str, Any]:
        context = context or {}
        text = self._stringify(summary)
        terms = self._extract_terms(text + " " + self._stringify(context))
        conflict = str(context.get("main_conflict") or ("预言家对跳" if "反跳" in terms or "跳预言家" in terms else "白天票型"))
        target = str(context.get("target") or "焦点位")
        special = self._special_role_line(terms)
        rule_line = self._rule_line(context)
        analysis = f"{rule_line}白天站边、归票和夜晚刀口混在一起，容易把结果当成当时就能知道的事实"
        if special:
            analysis = f"{special}也要单独拆开看，别和白天票型混成一个结论"
        plan = {
            "target": target,
            "claim": "复盘先拆过程，不拿结果倒推",
            "evidence": terms[:5] or ["站边", "归票", "刀口"],
            "uncertainty": "有些位置只是偏像，证据还不够写成铁狼",
            "phenomenon": f"主线在{conflict}",
            "analysis": analysis,
            "next_action": "先盘谁在带票，再盘谁从刀口里获利，最后决定谁值得留一轮",
        }
        natural = (
            f"这局先抓住{conflict}。别只看最后谁出局、谁吃刀，"
            "先盘白天谁在带票，谁只是跟票。证据不够的地方先写成“偏像”，别直接打成铁狼。"
        )
        if special:
            natural += f" {special}。"
        return {
            "title": "复盘总结",
            "short_chain": [plan["phenomenon"], plan["analysis"], plan["next_action"]],
            "natural_text": natural,
            "detail_steps": [
                {"label": "现象", "text": plan["phenomenon"]},
                {"label": "分析", "text": plan["analysis"]},
                {"label": "建议", "text": plan["next_action"]},
            ],
            "copyable_script": "复盘时可以这样记：先盘白天票型，再看刀口收益，最后把偏狼位和铁狼位分开。",
            "plan": plan,
        }

    def build_outputs(
        self,
        player_advices: dict[str, PlayerAdvice],
        good_advice: GoodSideAdvice,
        wolf_advice: WerewolfStrategyAnalysis,
        context: dict[str, Any] | None = None,
        player_states: list[Any] | None = None,
        events: list[Any] | None = None,
        evidence_store: dict[str, Any] | None = None,
        conflict_frame: Any | None = None,
    ) -> dict[str, Any]:
        context = context or {}
        states = {
            str(self._as_dict(state).get("player_id")): self._as_dict(state)
            for state in (player_states or [])
        }
        per_player = {
            player: self.humanize_player_advice(
                advice,
                self._player_context(
                    player,
                    context,
                    states.get(player, {}),
                    events or [],
                    evidence_store or {},
                    conflict_frame,
                ),
            )
            for player, advice in player_advices.items()
        }
        return {
            "players": per_player,
            "factions": {
                "good": self.humanize_faction_advice(good_advice, wolf_advice, "good", context),
                "wolf": self.humanize_faction_advice(good_advice, wolf_advice, "wolf", context),
                "reviewer": self.humanize_faction_advice(good_advice, wolf_advice, "reviewer", context),
            },
            "recap": self.humanize_recap(context=context),
        }

    def _player_plan(self, target: str, tags: list[str], stance: str, context: dict[str, Any]) -> dict[str, Any]:
        has_player_evidence = context.get("has_player_evidence")
        if has_player_evidence is False:
            return {
                "target": target,
                "claim": "发言/行动信息量不足",
                "evidence": [],
                "uncertainty": "当前没有足够的玩家相关事件或证据，不应套用通用站边模板",
                "phenomenon": f"{target} 的发言/行动信息不足，信息量不足",
                "analysis": "暂时缺少该玩家直接发言、被点名事件或主冲突相关证据",
                "next_action": f"{target} 这轮聊得少，后面至少要说清楚自己认哪边、为什么投这个票",
            }
        profile_summary = context.get("player_profile_summary") or {}
        profile = context.get("player_profile") or {}
        if profile_summary and profile.get("evidence_refs"):
            death = profile.get("death_or_exit") or {}
            title = "倒牌后怎么复盘" if death.get("reason") and death.get("reason") != "none" else "下一轮怎么说"
            return {
                "title": title,
                "target": target,
                "claim": "基于本局公开动作给建议",
                "evidence": profile.get("evidence_refs", []),
                "uncertainty": "这些只说明本局可见表达和投票，不应直接推出真实身份",
                "phenomenon": profile_summary["phenomenon"],
                "analysis": profile_summary["analysis"],
                "next_action": profile_summary["advice"],
                "strategy_profile": {
                    "action_tags": profile.get("action_tags", []),
                    "style_tags": profile.get("style_tags", []),
                    "clean_speeches": profile.get("clean_speeches", []),
                    "evidence_refs": profile.get("evidence_refs", []),
                },
            }
        uncertainty = "可能是狼队带节奏，也可能只是好人着急站边"
        if self._has(tags, "银水", "金水", "毒口", "守人", "开枪"):
            role_line = self._special_role_line(tags)
            return {
                "target": target,
                "claim": "神职信息要单独核对",
                "evidence": tags,
                "uncertainty": "神职信息可能是真的，也可能被悍跳或藏身份干扰",
                "phenomenon": f"{target} 的{role_line or '神职信息需要核对'}",
                "analysis": "神职信息不能脱离轮次和刀口单独使用",
                "next_action": f"让 {target} 补清楚轮次，再拆投票落点怎么走",
            }
        if self._has(tags, "跳预言家", "反跳", "查杀", "预言家"):
            follow_up = "验人链和警徽流" if context.get("has_sheriff") else "验人链和后续验人顺序"
            next_action = (
                "让他把验人顺序、警徽流和倒牌后的复盘位讲清楚"
                if context.get("has_sheriff")
                else "让他把验人顺序和倒牌后的复盘位讲清楚"
            )
            return {
                "target": target,
                "claim": "身份主线需要补完整",
                "evidence": tags,
                "uncertainty": "可能是真预在报验人，也可能是悍跳抢轮次",
                "phenomenon": f"{target} 在预言家对跳里",
                "analysis": f"光报查杀不够，还要看{follow_up}",
                "next_action": f"让 {target} 把" + next_action.removeprefix("让他把"),
            }
        if self._has(tags, "表水", "抗推", "被集火", "发言少"):
            return {
                "target": target,
                "claim": "给一轮表水空间",
                "evidence": tags,
                "uncertainty": "发言少不等于铁狼，也可能只是没把逻辑讲出来",
                "phenomenon": f"{target} 正在抗推位",
                "analysis": "场上压力集中，但他的表水还不完整",
                "next_action": f"让 {target} 先报狼坑、好人坑和最关键的一票，解释不出来再出",
            }
        if self._has(tags, "强推", "归票", "冲票", "带节奏") or "强推" in stance:
            return {
                "target": target,
                "claim": "需要重点追问",
                "evidence": tags or ["强推投票", "站边理由不足"],
                "uncertainty": uncertainty,
                "phenomenon": f"{target} 站边太快",
                "analysis": "推票很急，但第一理由还没说透",
                "next_action": f"先问 {target} 凭什么认这边，再看他说不说得出会改票的条件",
            }
        if self._has(tags, "投票"):
            return {
                "target": target,
                "claim": "票型态度需要解释",
                "evidence": tags,
                "uncertainty": "单独一票只能说明当前倾向，还不能直接推断阵营",
                "phenomenon": f"{target} 已经用投票表达站边",
                "analysis": "这票进入主冲突，需要补清楚第一理由和可能改票的条件",
                "next_action": f"让 {target} 说明这票更看重身份链、发言漏洞还是票型收益",
            }
        return {
            "target": target,
            "claim": "先补一层逻辑",
            "evidence": tags or ["公开发言", "当前站边"],
            "uncertainty": "这个位置不像铁狼，但不能直接放掉",
            "phenomenon": f"{target} 的站边还不够清楚",
            "analysis": "场上能看到态度，但看不到完整心路历程",
            "next_action": f"让 {target} 说清楚最像狼的位置、暂时认好的位置，以及什么信息会让他改票",
        }

    def _realize_player_plan(self, plan: dict[str, Any], style: str) -> str:
        if plan.get("strategy_profile"):
            return f"{plan['phenomenon']} {plan['analysis']}。{plan['next_action']} {plan['uncertainty']}。"
        return (
            f"{plan['phenomenon']}，这轮值得重点听一下。{plan['analysis']}。"
            f"先别急着打死，{plan['next_action']}。"
            f"{plan['uncertainty']}。如果解释不出来，再考虑放进抗推位。"
        )

    def _player_script(self, plan: dict[str, Any]) -> str:
        target = plan["target"]
        if "预言家对跳" in plan["phenomenon"]:
            if "警徽流" in plan["next_action"]:
                return f"{target}，你把验人顺序和警徽流讲清楚。你要是倒牌，场上先回头看谁？"
            return f"{target}，你把验人顺序讲清楚。你要是倒牌，场上先回头看谁？"
        if "神职" in plan["claim"]:
            return f"{target}，你把银水、毒口、守人或者开枪的轮次讲清楚，别只报结论。"
        if "抗推位" in plan["phenomenon"]:
            return f"{target}，你先别只喊冤。报一下狼坑、好人坑，还有你最想改掉哪一票。"
        return f"{target}，你把这轮站边摊开说：认的是身份，抓的是发言漏洞，还是哪一票最不对？什么情况你会改票？"

    def _tokens(self, advice: dict[str, Any], context: dict[str, Any]) -> list[str]:
        player_advice = {
            "player_id": advice.get("player_id", ""),
            "current_position": advice.get("current_position", ""),
            "best_next_sentence": advice.get("best_next_sentence", ""),
            "avoid_sentence": advice.get("avoid_sentence", ""),
        }
        specific_context = {
            "action_tags": context.get("action_tags", []),
            "stance": context.get("stance", ""),
            "related_event_text": context.get("related_event_text", []),
        }
        text = self._stringify(player_advice) + " " + self._stringify(specific_context)
        tags = [str(item) for item in context.get("action_tags", [])]
        return list(dict.fromkeys(tags + self._extract_terms(text)))

    def _player_context(
        self,
        player: str,
        context: dict[str, Any],
        state: dict[str, Any],
        events: list[Any],
        evidence_store: dict[str, Any],
        conflict_frame: Any | None,
    ) -> dict[str, Any]:
        related_events = []
        related_event_ids: set[str] = set()
        for event in events:
            data = self._as_dict(event)
            metadata = data.get("metadata") or {}
            if metadata.get("exclude_from_advice") or metadata.get("parse_warning") == "fragment_speech":
                continue
            if self._event_matches_player(data, player):
                related_events.append(data)
                if data.get("event_id"):
                    related_event_ids.add(str(data["event_id"]))

        conflict = self._as_dict(conflict_frame)
        conflict_players = {
            str(item)
            for key in ("side_a_players", "side_b_players", "review_priority_players")
            for item in conflict.get(key, [])
        }
        conflict_players.update(
            str(item)
            for item in (conflict.get("side_a_label", "") + " " + conflict.get("side_b_label", "")).split()
            if item.startswith("P")
        )
        conflict_evidence_ids = {str(item) for item in conflict.get("evidence_ids", [])}

        direct_labels: list[str] = []
        conflict_labels: list[str] = []
        for evidence_id, card in evidence_store.items():
            data = self._as_dict(card)
            affected = {str(item) for item in data.get("affected_players", [])}
            source_event_id = str(data.get("source_event_id", ""))
            label = str(data.get("short_label") or evidence_id)
            if player in affected or source_event_id in related_event_ids:
                direct_labels.append(label)
            elif player in conflict_players and (str(evidence_id) in conflict_evidence_ids or source_event_id in conflict_evidence_ids):
                conflict_labels.append(label)

        profile = build_player_profile(events, player)
        profile_summary = summarize_player_profile(profile)
        action_tags = list(dict.fromkeys([*(state.get("action_tags") or []), *(profile.get("action_tags") or [])]))
        return {
            **context,
            **state,
            "target": player,
            "has_player_evidence": bool(related_events or direct_labels or conflict_labels or profile.get("evidence_refs")),
            "related_event_text": [str(event.get("content", "")) for event in related_events[:5]],
            "direct_evidence_labels": list(dict.fromkeys(direct_labels))[:4],
            "related_evidence_labels": list(dict.fromkeys(direct_labels + conflict_labels))[:6],
            "action_tags": action_tags,
            "player_profile": profile,
            "player_profile_summary": profile_summary,
        }

    def _event_matches_player(self, event: dict[str, Any], player: str) -> bool:
        if str(event.get("actor") or "") == player:
            return True
        target = event.get("target")
        if isinstance(target, str) and player in target:
            return True
        if isinstance(target, list) and player in target:
            return True
        content = str(event.get("content") or "")
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(player)}(?!\d)", content, re.I):
            return True
        return False

    def _attach_player_evidence(self, target: str, plan: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        summaries = context.get("direct_evidence_labels") or context.get("related_event_text") or []
        if not summaries:
            return plan
        summary = re.sub(r"\s+", " ", str(summaries[0])).strip()
        if not summary:
            return plan
        if len(summary) > 36:
            summary = summary[:36] + "..."
        updated = dict(plan)
        updated["analysis"] = f"{plan['analysis']}。这段要和原话一起看：“{summary}”"
        return updated

    def _extract_terms(self, text: str) -> list[str]:
        terms = [term for group in WEREWOLF_TERMS.values() for term in group]
        extra = ["强推", "投票", "查杀", "预言家", "表水", "被集火", "发言少"]
        return [term for term in terms + extra if term in text]

    def _special_role_line(self, terms: list[str]) -> str:
        found = [term for term in ["银水", "毒口", "守人", "开枪", "金水", "刀口"] if term in terms]
        return "、".join(found) + "要按轮次核对" if found else ""

    def _rule_line(self, context: dict[str, Any]) -> str:
        if context.get("win_condition") == "kill_all":
            win = "当前是屠城规则，要一起看总人数、剩余轮次和抗推节奏。"
        else:
            win = "当前是屠边规则，要留意神职边和平民边哪一边更接近被清空。"
        sheriff = "有警长时再单独核对警徽归属和警长归票。" if context.get("has_sheriff") else "本局无警长，只看验人计划和公开票型。"
        return win + sheriff

    def _has(self, terms: list[str], *needles: str) -> bool:
        return any(needle in terms for needle in needles)

    def _first_player(self, good: dict[str, Any]) -> str:
        suggestions = good.get("next_vote_suggestions") or []
        if suggestions and isinstance(suggestions[0], dict):
            return str(suggestions[0].get("player") or "")
        return ""

    def _first_action(self, options: Any) -> str:
        if not options:
            return ""
        item = options[0]
        if isinstance(item, dict):
            return str(item.get("action") or "")
        return str(item)

    def _as_dict(self, value: Any) -> dict[str, Any]:
        if value is None:
            return {}
        if hasattr(value, "model_dump"):
            return value.model_dump()
        if isinstance(value, dict):
            return value
        return {"text": str(value)}

    def _stringify(self, value: Any) -> str:
        if value is None:
            return ""
        if hasattr(value, "model_dump"):
            value = value.model_dump()
        return str(value)


_DEFAULT_REALIZER = StyleRealizer()


def humanize_player_advice(advice: PlayerAdvice | dict[str, Any], context: dict[str, Any] | None = None, style: str = "natural") -> dict[str, Any]:
    return _DEFAULT_REALIZER.humanize_player_advice(advice, context=context, style=style)


def humanize_faction_advice(
    good_advice: GoodSideAdvice | dict[str, Any] | None = None,
    wolf_advice: WerewolfStrategyAnalysis | dict[str, Any] | None = None,
    perspective: str = "good",
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return _DEFAULT_REALIZER.humanize_faction_advice(good_advice, wolf_advice, perspective, context)


def humanize_recap(summary: Any = None, context: dict[str, Any] | None = None, style: str = "natural") -> dict[str, Any]:
    return _DEFAULT_REALIZER.humanize_recap(summary=summary, context=context, style=style)
