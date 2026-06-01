from __future__ import annotations

from typing import Any

from .schema import GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis


WEREWOLF_TERMS = {
    "claims": ["跳预言家", "反跳", "悍跳", "退水", "拍身份", "藏身份"],
    "votes": ["站边", "归票", "分票", "冲票", "抗推", "带节奏", "倒钩", "垫飞"],
    "roles": ["查验", "刀口", "银水", "金水", "毒口", "守人", "开枪"],
    "coach": [
        "先别急着打死",
        "这个点要追问",
        "让他补一层逻辑",
        "先看票型，不要只听发言",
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
        natural = self._realize_player_plan(plan, style)
        script = self._player_script(plan)
        return {
            "title": "下一轮怎么说",
            "short_chain": [plan["phenomenon"], plan["reason"], plan["next_action"]],
            "natural_text": natural,
            "detail_steps": [
                {"label": "现象", "text": plan["phenomenon"]},
                {"label": "原因", "text": plan["reason"]},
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

        if perspective == "wolf":
            plan = {
                "target": target,
                "claim": "别把狼队动作做得太整齐",
                "evidence": ["白天推票", "站边节奏", "队友关系"],
                "uncertainty": "场上有人会盘倒钩，也有人只看谁在冲票",
                "phenomenon": "狼队容易露出组织性",
                "reason": "连续保人或一起冲票太显眼",
                "next_action": "发言只用公开信息，别替队友补太多逻辑",
            }
            natural = (
                "狼队这轮最怕动作太整齐。别为了保队友把话说满，也别几个人一起冲票。"
                "发言只用白天能看到的信息，给自己留回头路。"
            )
            script = "我先按公开信息聊，这张牌我暂时不站死。先听他把表水和票型解释完。"
        elif perspective == "reviewer":
            plan = {
                "target": target,
                "claim": "复盘时先拆白天票型",
                "evidence": ["身份声明", "归票过程", "刀口收益"],
                "uncertainty": "夜死会影响判断，但不能反过来替代白天逻辑",
                "phenomenon": "结果容易盖住过程",
                "reason": "大家会被出局和刀口带着走",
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
                "reason": "只听谁声音大容易被带节奏",
                "next_action": f"先问 {target} 的第一理由，再看票型，不要直接打死",
            }
            natural = (
                f"好人这轮先别急着把 {target} 打死。让焦点位把站边的第一理由说清楚，"
                "再看谁在归票、谁只是跟票。解释不出来，再考虑放进抗推位。"
            )
            script = f"{target}，你先说站边的第一理由。是认身份、看发言漏洞，还是看票型？别只说感觉。"

        return {
            "title": {"good": "好人这轮怎么打", "wolf": "狼队复盘提醒", "reviewer": "整局怎么复盘"}.get(perspective, "阵营建议"),
            "perspective": perspective,
            "short_chain": [plan["phenomenon"], plan["reason"], plan["next_action"]],
            "natural_text": natural,
            "detail_steps": [
                {"label": "现象", "text": plan["phenomenon"]},
                {"label": "原因", "text": plan["reason"]},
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
        reason = "白天站边、归票和夜晚刀口混在一起，容易把结果当成当时就能知道的事实"
        if special:
            reason = f"{special}也要单独拆开看，别和白天票型混成一个结论"
        plan = {
            "target": target,
            "claim": "复盘先拆过程，不拿结果倒推",
            "evidence": terms[:5] or ["站边", "归票", "刀口"],
            "uncertainty": "有些位置只是偏像，证据还不够写成铁狼",
            "phenomenon": f"主线在{conflict}",
            "reason": reason,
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
            "short_chain": [plan["phenomenon"], plan["reason"], plan["next_action"]],
            "natural_text": natural,
            "detail_steps": [
                {"label": "现象", "text": plan["phenomenon"]},
                {"label": "原因", "text": plan["reason"]},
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
    ) -> dict[str, Any]:
        context = context or {}
        states = {
            str(self._as_dict(state).get("player_id")): self._as_dict(state)
            for state in (player_states or [])
        }
        per_player = {
            player: self.humanize_player_advice(
                advice,
                {
                    **context,
                    **states.get(player, {}),
                    "target": player,
                },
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
        uncertainty = "可能是狼队带节奏，也可能只是好人着急站边"
        if self._has(tags, "银水", "金水", "毒口", "守人", "开枪"):
            role_line = self._special_role_line(tags)
            return {
                "target": target,
                "claim": "神职信息要单独核对",
                "evidence": tags,
                "uncertainty": "神职信息可能是真的，也可能被悍跳或藏身份干扰",
                "phenomenon": role_line or "场上出现神职信息",
                "reason": "神职信息不能脱离轮次和刀口单独使用",
                "next_action": "让相关位置补清楚轮次，再看票型怎么落",
            }
        if self._has(tags, "跳预言家", "反跳", "查杀", "预言家"):
            return {
                "target": target,
                "claim": "身份主线需要补完整",
                "evidence": tags,
                "uncertainty": "可能是真预在报验人，也可能是悍跳抢轮次",
                "phenomenon": f"{target} 在预言家对跳里",
                "reason": "光报查杀不够，还要看验人链和警徽流",
                "next_action": "让他把验人顺序、警徽流和倒牌后复查位讲清楚",
            }
        if self._has(tags, "表水", "抗推", "被集火", "发言少"):
            return {
                "target": target,
                "claim": "给一轮表水空间",
                "evidence": tags,
                "uncertainty": "发言少不等于铁狼，也可能只是没把逻辑讲出来",
                "phenomenon": f"{target} 正在抗推位",
                "reason": "场上压力集中，但他的表水还不完整",
                "next_action": "让他先报狼坑、好人坑和最关键的一票，解释不出来再出",
            }
        if self._has(tags, "强推", "归票", "投票", "冲票", "带节奏") or "强推" in stance:
            return {
                "target": target,
                "claim": "需要重点追问",
                "evidence": tags or ["强推投票", "站边理由不足"],
                "uncertainty": uncertainty,
                "phenomenon": f"{target} 站边太快",
                "reason": "推票很急，但第一理由还没说透",
                "next_action": "先问他凭什么认这边，再看他说不说得出会改票的条件",
            }
        return {
            "target": target,
            "claim": "先补一层逻辑",
            "evidence": tags or ["公开发言", "当前站边"],
            "uncertainty": "这个位置不像铁狼，但不能直接放掉",
            "phenomenon": f"{target} 的站边还不够清楚",
            "reason": "场上能看到态度，但看不到完整心路历程",
            "next_action": "让他说清楚最像狼的位置、暂时认好的位置，以及什么信息会让他改票",
        }

    def _realize_player_plan(self, plan: dict[str, Any], style: str) -> str:
        return (
            f"{plan['phenomenon']}，这轮值得重点听一下。{plan['reason']}。"
            f"先别急着打死，{plan['next_action']}。"
            f"{plan['uncertainty']}。如果解释不出来，再考虑放进抗推位。"
        )

    def _player_script(self, plan: dict[str, Any]) -> str:
        target = plan["target"]
        if "预言家对跳" in plan["phenomenon"]:
            return f"{target}，你把验人顺序和警徽流讲清楚。你要是倒牌，场上先复查谁？"
        if "神职" in plan["claim"]:
            return f"{target}，你把银水、毒口、守人或者开枪的轮次讲清楚，别只报结论。"
        if "抗推位" in plan["phenomenon"]:
            return f"{target}，你先别只喊冤。报一下狼坑、好人坑，还有你最想改掉哪一票。"
        return f"{target}，你先说站边的第一理由。是认身份、看发言漏洞，还是看票型？什么情况你会改票？"

    def _tokens(self, advice: dict[str, Any], context: dict[str, Any]) -> list[str]:
        text = self._stringify(advice) + " " + self._stringify(context)
        tags = [str(item) for item in context.get("action_tags", [])]
        return list(dict.fromkeys(tags + self._extract_terms(text)))

    def _extract_terms(self, text: str) -> list[str]:
        terms = [term for group in WEREWOLF_TERMS.values() for term in group]
        extra = ["强推", "投票", "查杀", "预言家", "表水", "被集火", "发言少"]
        return [term for term in terms + extra if term in text]

    def _special_role_line(self, terms: list[str]) -> str:
        found = [term for term in ["银水", "毒口", "守人", "开枪", "金水", "刀口"] if term in terms]
        return "、".join(found) + "要按轮次核对" if found else ""

    def _has(self, terms: list[str], *needles: str) -> bool:
        return any(needle in terms for needle in needles)

    def _first_player(self, good: dict[str, Any]) -> str:
        suggestions = good.get("next_vote_suggestions") or []
        if suggestions and isinstance(suggestions[0], dict):
            return str(suggestions[0].get("player") or "")
        return ""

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
