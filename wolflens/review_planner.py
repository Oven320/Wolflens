from __future__ import annotations

from typing import Any


def build_review_plan(profile: dict[str, Any]) -> dict[str, Any]:
    player = str(profile.get("player_id") or "")
    tags = list(profile.get("style_tags") or [])
    legacy = list(profile.get("legacy_info") or [])
    conflicts = list(profile.get("core_conflicts") or [])
    death = profile.get("death_or_exit") or {}

    must_mention = _must_mention(profile)
    must_not = []
    if death.get("status") != "alive":
        must_not.append(f"下一轮 {player} 怎么说")
        must_not.append(f"{player} 下一轮")
    if player == "P7" and "警长位" in tags:
        must_not.append("P3/P5 给 P7 压力")
        must_not.append("P3、P5 投 P7 是压力票")

    plan = {
        "selected_player": player,
        "main_identity": tags[:5],
        "must_mention": must_mention,
        "must_not_mention": must_not,
        "analysis_angle": _analysis_angles(profile),
        "good_faction_focus": _good_focus(profile),
        "wolf_faction_focus": _wolf_focus(profile),
        "style_guidance": _style_guidance(profile),
        "evidence_refs": profile.get("evidence_refs", []),
        "valid": True,
        "issues": [],
    }
    if not player or not profile.get("valid_player", True):
        plan["valid"] = False
        plan["issues"].append("invalid_selected_player")
    if player == "P7" and "夜死信息位" in tags and not legacy:
        plan["valid"] = False
        plan["issues"].append("night_dead_p7_missing_legacy_info")
    if not plan["evidence_refs"]:
        plan["issues"].append("missing_evidence_refs")
    return plan


def _must_mention(profile: dict[str, Any]) -> list[str]:
    player = profile["player_id"]
    tags = profile.get("style_tags") or []
    items = [player]
    if "警长位" in tags:
        items.extend(["警长", "警徽"])
    if "预言家对跳位" in tags:
        items.extend(["预言家对跳", "警徽流"])
    if "夜死信息位" in tags:
        items.extend(["第一夜死亡", "遗留信息"])
    if player == "P7":
        items.extend(["P3", "P8", "P6", "P2", "警徽流"])
    if player == "P8":
        items.extend(["P7", "警徽流", "第二天被放逐", "P5", "P9"])
    if player in {"P5", "P9"}:
        items.extend(["P5", "P9", "踩队友做身份", "倒钩补票"])
    if player in {"P6", "P7"}:
        items.extend(["P6", "P7", "主线票型"])
    if player == "P4":
        items.extend(["P8 金水", "接警徽", "归票"])
    if player == "P10":
        items.extend(["P2", "留活口", "第三天被放逐"])
    return _dedupe(items)


def _analysis_angles(profile: dict[str, Any]) -> list[str]:
    player = profile["player_id"]
    tags = profile.get("style_tags") or []
    conflicts = profile.get("core_conflicts") or []
    angles = []
    if player == "P7" and "警长位" in tags:
        angles.extend([
            "P7 第一天下 P6 是验 P2 查杀线，不是普通顺票。",
            "P7 第一夜死亡后警徽给 P3，说明 P8 进入第二天重点处理位。",
            "P7 生前需要把出 P6 的收益和风险讲得更清楚。",
        ])
    elif player == "P8":
        angles.extend([
            "P8 被 P7 警徽流打到，第二天表水要先回应警徽流。",
            "P8 遗言反打 P5/P9，要看有没有票型依据。",
        ])
    elif "P5/P9 决赛圈互打" in conflicts:
        angles.append("P5 和 P9 的争议不在于谁投对了，而是谁的票更像提前做身份。")
    elif "P6/P7 多轮互打" in conflicts:
        angles.append("P6/P7 互打要和 P2/P10 主线分开看，不能只看谁打得更连贯。")
    else:
        focus = profile.get("review_focus")
        if focus:
            angles.append(focus)
    if profile.get("death_or_exit", {}).get("status") != "alive":
        angles.append("倒牌/出局后重点是遗留信息怎么被继承，不写后续发言。")
    return _dedupe(angles)


def _good_focus(profile: dict[str, Any]) -> list[str]:
    return [
        profile.get("good_perspective_read") or "好人先按公开发言、票型和死亡信息复盘。",
        "警长票、放逐票和警徽移交要分开，不混成同一种压力。",
    ]


def _wolf_focus(profile: dict[str, Any]) -> list[str]:
    return [
        profile.get("wolf_perspective_value") or "狼人只利用公开分歧，不编造夜间真相。",
        "狼队可以借焦点位压力推抗推，但动作太整齐会暴露组织性。",
    ]


def _style_guidance(profile: dict[str, Any]) -> str:
    if profile.get("death_or_exit", {}).get("status") != "alive":
        return "用倒牌信息、遗留票型、警徽流继承来写，不写下一轮发言。"
    return "用玩家自己的发言、投票、被打点写，避免泛泛说不要被带节奏。"


def _dedupe(values: list[str]) -> list[str]:
    result = []
    seen = set()
    for value in values:
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result
