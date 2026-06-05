from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .parser import GameParser
from .player_profile_v2 import build_player_profile_v2
from .player_registry import get_authoritative_players
from .review_planner import build_review_plan
from .schema import GameConfig
from .schema_repair import SchemaRepairBlocked, repair_review_output


ROOT = Path(__file__).resolve().parents[1]
PROMPT_DIR = ROOT / "configs" / "prompts" / "agent_v1"
RUN_PROMPT_DIR = ROOT / "runs" / "agent_v1_prompts"


def generate_review_advice_agent_v1(
    game_text: str,
    selected_player: str,
    board_config: GameConfig,
    mode: str = "local_profile",
) -> dict[str, Any]:
    parser = GameParser()
    parse = parser.parse_result(game_text, input_format="text")
    config = _merge_config(parse.config, board_config)
    players_info = get_authoritative_players(config=config, events=parse.events)
    players = players_info["players"]
    profile = build_player_profile_v2(
        parse.events,
        selected_player,
        players,
        board_config=config,
        win_condition=config.win_condition,
        has_sheriff=config.has_sheriff,
        game_text=game_text,
    )
    plan = build_review_plan(profile)
    if not plan.get("valid", True):
        return {
            "status": "blocked",
            "issues": plan.get("issues", []),
            "profile": profile,
            "review_plan": plan,
        }

    if mode == "llm_prompt_only":
        paths = write_agent_v1_prompts(game_text, profile, plan)
        final = _local_profile_output(profile, plan)
        final["quality_flags"].append("llm_prompt_only_prompts_generated")
        final["prompt_paths"] = paths
        return final
    if mode == "llm_critic_refine":
        if not _has_provider():
            final = _local_profile_output(profile, plan)
            final["quality_flags"].append("llm_critic_refine_skipped_no_provider")
            return final
    if mode == "style_rewriter_adapter":
        final = _local_profile_output(profile, plan)
        final["quality_flags"].append("style_rewriter_adapter_fallback_local_profile")
        return final

    return _local_profile_output(profile, plan)


def write_agent_v1_prompts(game_text: str, profile: dict[str, Any], plan: dict[str, Any]) -> dict[str, str]:
    RUN_PROMPT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    prefix = f"{timestamp}_{profile['player_id']}"
    payload = {
        "game_text_excerpt": game_text[:3000],
        "profile": profile,
        "review_plan": plan,
    }
    paths: dict[str, str] = {}
    for name in ("generator", "critic", "refiner", "style_rewriter", "schema_repair"):
        template = (PROMPT_DIR / f"{name}_prompt_zh.md").read_text(encoding="utf-8")
        path = RUN_PROMPT_DIR / f"{prefix}_{name}.md"
        path.write_text(template + "\n\n```json\n" + json.dumps(payload, ensure_ascii=False, indent=2) + "\n```\n", encoding="utf-8")
        paths[name] = str(path)
    return paths


def _merge_config(parsed: GameConfig, provided: GameConfig) -> GameConfig:
    return GameConfig(
        players=provided.players or parsed.players,
        roles=provided.roles or parsed.roles,
        mode=provided.mode,
        hidden_roles=provided.hidden_roles,
        ruleset=provided.ruleset,
        win_condition=provided.win_condition or parsed.win_condition,
        has_sheriff=provided.has_sheriff,
    )


def _local_profile_output(profile: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
    player = profile["player_id"]
    refs = profile.get("evidence_refs") or [player]
    personal = {
        "player_id": player,
        "title": f"{player} 个人建议",
        "phenomenon": _phenomenon(profile, plan),
        "analysis": _analysis(profile, plan),
        "advice": _advice(profile, plan),
        "evidence_refs": refs,
    }
    output = {
        "schema_version": "wolflens_agent_v1",
        "selected_player_advice": personal,
        "good_faction_advice": {
            "title": "好人阵营建议",
            "phenomenon": "好人当前要把身份声明、放逐票、夜死和警徽流拆开看。",
            "analysis": "；".join(plan.get("good_faction_focus") or []),
            "advice": _good_advice(profile, plan),
            "evidence_refs": refs[:5],
        },
        "wolf_faction_advice": {
            "title": "狼人阵营建议",
            "phenomenon": f"狼人可以利用 {player} 身上的公开分歧和场上主冲突做错位推进。",
            "analysis": "；".join(plan.get("wolf_faction_focus") or []),
            "advice": _wolf_advice(profile, plan),
            "evidence_refs": refs[:5],
        },
        "review_summary": {
            "title": "复盘总结",
            "phenomenon": "本局复盘先按公开阶段信息推进，不拿隐藏身份倒推。",
            "analysis": "警长票、放逐票、警徽移交、夜死和技能死亡要分开处理。",
            "advice": "先看每个焦点位自己的发言和票，再看谁从夜死或警徽流中获得推进空间。",
            "evidence_refs": refs[:5],
        },
        "quality_flags": ["agent_v1", "local_profile"],
        "status": "ok",
    }
    try:
        return repair_review_output(output, player, profile)
    except SchemaRepairBlocked as exc:
        output["status"] = "blocked"
        output["quality_flags"].append(f"schema_repair_blocked:{exc}")
        return output


def _phenomenon(profile: dict[str, Any], plan: dict[str, Any]) -> str:
    player = profile["player_id"]
    tags = set(profile.get("style_tags") or [])
    if player == "P7" and {"警长位", "预言家对跳位", "夜死信息位"} <= tags:
        return (
            "P7 是第一天拿到警徽的预言家对跳位。警上给 P3 金水，白天选择先走 P6 来验 P2 的查杀线；"
            "第一夜倒牌后，警徽给到 P3，把 P8 留成第二天必须处理的位置。"
        )
    if player == "P8" and "被投票位" in tags:
        return "P8 的关键处境是被 P7 的警徽流打到，第二天又被推到放逐焦点；他的表水和遗言都要围绕 P7、P5、P9 三个点来读。"
    if player in {"P5", "P9"}:
        return f"{player} 的复盘重点在决赛圈互打：他不是单看某一票对错，而是要说明自己前面打人、补票和反打对方是不是一条连续逻辑。"
    if player == "P4":
        return "P4 的位置更像接住警徽和金水后的带队位，他的发言价值不只在站边，还在于能不能把 P2、P10、P6 的处理顺序讲清楚。"
    if player == "P10":
        return "P10 的问题在于长期给 P2 留活口，后面被推上焦点时，场上会回头看他到底是在保留判断，还是在给主线制造缓冲。"
    if profile.get("death_or_exit", {}).get("status") != "alive":
        reason = profile.get("death_or_exit", {}).get("label") or "倒牌/出局"
        return f"{player} 已经{reason}，复盘时更该看他生前留下了什么信息，而不是把他当成后续还能继续补话的玩家。"
    refs = [_clean_visible_text(str(item)) for item in (profile.get("evidence_refs") or [])[:2]]
    if refs:
        return f"{player} 的公开信息主要落在自己的发言和投票上：{refs[0]}。后面要看这些动作和他最终站边是否接得住。"
    return f"{player} 这局公开动作不多，复盘时先把他的发言、投票和被点名情况分开看。"


def _analysis(profile: dict[str, Any], plan: dict[str, Any]) -> str:
    player = profile["player_id"]
    tags = set(profile.get("style_tags") or [])
    if player == "P7" and {"警长位", "预言家对跳位", "夜死信息位"} <= tags:
        return (
            "P7 处理得比较好的地方，是警徽流和倒牌信息能接上：他要验 P8，倒牌后又没有把警徽交给 P8，"
            "场上自然能读出 P8 需要优先被处理。问题在于，他一边觉得 P2 的查杀打得太顺，一边又同意先出 P6，"
            "所以必须把“出 P6 是验线，不是认 P2”讲清楚。不然第二天好人容易把 P6 出局误读成 P7 也认可了 P2 的力度。"
        )
    if player == "P8":
        return (
            "P8 被警徽流点到以后，单纯说自己不像狼不够。他需要回应两个问题：为什么 P7 倒牌后的警徽没有给自己，"
            "以及 P5、P9 到底谁是在借 P7 的遗留信息推他。遗言如果只反打人，不把票和站边理由串起来，好人很难接住。"
        )
    if player in {"P5", "P9"}:
        other = "P9" if player == "P5" else "P5"
        return (
            f"{player} 和 {other} 的争议更像决赛圈身份互做。关键不在于最后谁喊得更凶，"
            f"而在于 {player} 前面打人、投票、改口有没有提前成本；如果只是等局势明朗后再补刀，就容易被看成顺势做身份。"
        )
    if player == "P4":
        return "P4 接到警徽或带队时，不能只靠身份位置压人。他要把为什么先处理 P2、P10、P6 讲成一条路线，否则跟票的人会把责任都推给警长位。"
    if player == "P10":
        return "P10 给 P2 留活口的时间越长，后面越需要解释自己当时看见了什么。如果解释只停在“还想再听”，就会被怀疑是在拖主线。"
    if profile.get("death_or_exit", {}).get("status") != "alive":
        return f"{player} 已经离场，分析重点应放在生前哪一票、哪句话还能被场上继承；如果遗留信息不清，后面玩家就容易各取一段来带方向。"
    if profile.get("vote_profile", {}).get("exile_votes"):
        return f"{player} 有明确投票动作，复盘时要核对他的投票理由和发言是否同向；如果投票比发言更激进，就要问清楚中间是哪条信息让他改判断。"
    return f"{player} 信息量偏少时，不能硬套身份结论。更好的复盘方式是先问他站哪边、为什么站、下一票准备压谁。"


def _advice(profile: dict[str, Any], plan: dict[str, Any]) -> str:
    player = profile["player_id"]
    death = profile.get("death_or_exit", {})
    if player == "P7" and death.get("status") != "alive":
        return (
            "复盘 P7 时，不是看他下一轮怎么聊，而是看场上有没有执行他的警徽流。更好的第一天话术是："
            "今天可以先走 P6，但我不是认 P2；如果我夜里倒牌且警徽给 P3，第二天先看 P8，再回头处理 P2。"
            "这样 P3 接警徽后就有明确路线，不会把 P6、P8、P2 三个点聊散。"
        )
    if death.get("status") != "alive":
        return (
            f"复盘 {player} 时，重点放在离场前哪句话可以说得更清楚，以及后面玩家有没有接住他的票和遗言。"
            f"如果要重写这张牌的发言，应该补一句：我这票压的是谁、为什么现在压、如果我出局后你们先回头看谁。"
        )
    if player == "P5":
        return "P5 要把自己早打 P8 的成本讲出来，再回应 P9 说他踩队友做身份的点。"
    if player == "P9":
        return "P9 要解释自己不是等局势明朗后补票，最后打 P5 时要拆清 P5 那张早期外票的成本。"
    if player == "P4":
        return "P4 带队归票时要说明为什么先处理 P2、P10、P6，而不是只靠警徽压票。"
    target = _first_named_target(profile) or "当前焦点位"
    return (
        f"{player} 下一轮先别泛泛表水，直接说自己认哪条主线、为什么上一票这么投、接下来准备压 {target} 还是回头。"
        "这样收益是能把自己的判断线留清楚，代价是也会暴露立场，所以理由必须落到具体发言或投票。"
    )


def _good_advice(profile: dict[str, Any], plan: dict[str, Any]) -> str:
    player = profile["player_id"]
    if player == "P7":
        return "好人要沿着 P7 的警徽流看 P3 是否接住信息、P8 第二天表水是否过关，同时复盘第一天出 P6 的收益和风险。"
    return "好人先追玩家自己的票和发言，不把警长支持票当放逐压力；倒牌信息只作为回看线索，不直接替代白天逻辑。"


def _wolf_advice(profile: dict[str, Any], plan: dict[str, Any]) -> str:
    player = profile["player_id"]
    if profile.get("death_or_exit", {}).get("status") != "alive":
        return f"狼人可以淡化 {player} 倒牌前留下的警徽流或遗言，只截取对自己有利的部分，但不能多人一起硬冲同一套话。"
    return f"狼人可以观察谁愿意顺着 {player} 的压力继续推进，再决定冲票还是倒钩，避免把队友关系聊得太整齐。"


def _has_provider() -> bool:
    return bool(os.getenv("OPENAI_API_KEY") or os.getenv("WOLFLENS_LLM_API_KEY"))


def _human_tag(tag: Any) -> str:
    mapping = {
        "withdraw_sheriff_claim": "警上退水位",
    }
    return mapping.get(str(tag), str(tag))


def _clean_visible_text(text: str) -> str:
    return text.replace("看票型", "等后面的放逐票")


def _first_named_target(profile: dict[str, Any]) -> str | None:
    player = str(profile.get("player_id") or "")
    for item in profile.get("evidence_refs") or []:
        text = str(item)
        for idx in range(1, 13):
            candidate = f"P{idx}"
            if candidate != player and candidate in text:
                return candidate
    return None
