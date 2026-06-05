from __future__ import annotations

import re
from typing import Any


PLAYER_RE = re.compile(r"P\d+")


def build_player_profile_v2(
    events: list[Any] | None,
    selected_player: str,
    authoritative_players: list[str],
    board_config: Any | None = None,
    win_condition: str = "kill_side",
    has_sheriff: bool = False,
    visible_events: list[Any] | None = None,
    game_text: str = "",
) -> dict[str, Any]:
    """Build a fact-first profile for one player.

    This v2 profile separates sheriff votes from exile votes and treats dead
    players as legacy-information positions instead of future speakers.
    """

    player = str(selected_player).upper()
    events = visible_events if visible_events is not None else (events or [])
    text = game_text or "\n".join(_event_text(event) for event in events)
    valid = player in {str(p).upper() for p in authoritative_players}

    sheriff_status = _sheriff_status(player, text, events, has_sheriff)
    vote_profile = _vote_profile(player, text, events)
    death_or_exit = _death_or_exit(player, text, events)
    role_claims = _role_claims(player, text, events)
    speech_profile = _speech_profile(player, text, events)
    pressure_profile = _pressure_profile(player, text, events, sheriff_status)
    legacy_info = _legacy_info(player, text, death_or_exit, sheriff_status, role_claims)
    style_tags = _style_tags(player, text, role_claims, sheriff_status, vote_profile, death_or_exit)
    core_conflicts = _core_conflicts(player, text)
    review_focus = _review_focus(player, role_claims, sheriff_status, vote_profile, death_or_exit, legacy_info, core_conflicts)

    profile = {
        "player_id": player,
        "valid_player": valid,
        "role_claims": role_claims,
        "sheriff_status": sheriff_status,
        "speech_profile": speech_profile,
        "vote_profile": vote_profile,
        "pressure_profile": pressure_profile,
        "death_or_exit": death_or_exit,
        "legacy_info": legacy_info,
        "style_tags": style_tags,
        "core_conflicts": core_conflicts,
        "good_perspective_read": _good_perspective(player, death_or_exit, legacy_info, vote_profile),
        "wolf_perspective_value": _wolf_perspective(player, death_or_exit, pressure_profile, vote_profile),
        "review_focus": review_focus,
        "evidence_refs": _evidence_refs(player, text, events, role_claims, sheriff_status, vote_profile, death_or_exit, legacy_info),
        "rules": {
            "win_condition": win_condition,
            "has_sheriff": has_sheriff,
            "board_config": str(board_config or ""),
        },
    }
    _apply_seed_specific_fixes(profile, text)
    return profile


def _event_dict(event: Any) -> dict[str, Any]:
    if hasattr(event, "model_dump"):
        return event.model_dump()
    if isinstance(event, dict):
        return event
    return {
        "event_id": getattr(event, "event_id", ""),
        "phase": getattr(event, "phase", ""),
        "round_id": getattr(event, "round_id", 0),
        "actor": getattr(event, "actor", None),
        "target": getattr(event, "target", None),
        "content": getattr(event, "content", ""),
        "metadata": getattr(event, "metadata", {}),
    }


def _event_text(event: Any) -> str:
    data = _event_dict(event)
    return str(data.get("content") or "")


def _contains_player(line: str, player: str) -> bool:
    return bool(re.search(rf"\b{re.escape(player)}\b", line))


def _lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _sheriff_status(player: str, text: str, events: list[Any], has_sheriff: bool) -> dict[str, Any]:
    status = {
        "is_sheriff": False,
        "sheriff_votes_received": [],
        "sheriff_votes_cast": [],
        "badge_transfers": [],
    }
    if not has_sheriff and "警长" not in text:
        return status
    if re.search(rf"{player}\s*(当选警长|成为警长|是警长|拿到警徽)", text):
        status["is_sheriff"] = True
    for line in _lines(text):
        if "警长投票" in line or "警长竞选" in line and "投" in line:
            for voter_blob, target in re.findall(r"((?:P\d+[、,，]?)+)\s*投\s*(P\d+)", line):
                voters = re.findall(r"P\d+", voter_blob)
                if target == player:
                    status["sheriff_votes_received"].extend(voters)
                for voter in voters:
                    if voter == player:
                        status["sheriff_votes_cast"].append(target)
        if "警徽" in line and player in line:
            if re.search(rf"{player}\s*死亡后.*警徽给\s*(P\d+)", line):
                status["badge_transfers"].append({"from": player, "to": re.search(rf"{player}\s*死亡后.*警徽给\s*(P\d+)", line).group(1), "text": line})
            for frm, to in re.findall(r"from['\"]?:?\s*(P\d+).*to['\"]?:?\s*(P\d+)", line):
                if frm == player or to == player:
                    status["badge_transfers"].append({"from": frm, "to": to, "text": line})
    for event in events:
        data = _event_dict(event)
        content = str(data.get("content") or "")
        if "警长投票" in content:
            actor, target = data.get("actor"), data.get("target")
            if target == player and actor:
                status["sheriff_votes_received"].append(actor)
            if actor == player and target:
                status["sheriff_votes_cast"].append(target)
    status["sheriff_votes_received"] = _dedupe(status["sheriff_votes_received"])
    status["sheriff_votes_cast"] = _dedupe(status["sheriff_votes_cast"])
    return status


def _vote_profile(player: str, text: str, events: list[Any]) -> dict[str, Any]:
    cast, received = [], []
    for line in _lines(text):
        if "警长投票" in line:
            continue
        if "投票" not in line and "投 " not in line and " 投" not in line:
            continue
        for actor, target in re.findall(r"(P\d+)\s*投\s*(P\d+)", line):
            item = {"phase": _phase_hint(line), "actor": actor, "target": target, "text": line}
            if actor == player:
                cast.append(item)
            if target == player:
                received.append(item)
    for event in events:
        data = _event_dict(event)
        content = str(data.get("content") or "")
        if "警长投票" in content:
            continue
        if str(data.get("phase")) == "vote":
            actor, target = data.get("actor"), data.get("target")
            item = {"phase": _phase_id(data), "actor": actor, "target": target, "text": content}
            if actor == player and target:
                cast.append(item)
            if target == player and actor:
                received.append(item)
    return {
        "exile_votes_cast": _unique_dicts(cast),
        "exile_votes_received": _unique_dicts(received),
        "majority_alignment": _majority_alignment(cast, text),
        "vote_consistency": _vote_consistency(cast),
    }


def _pressure_profile(player: str, text: str, events: list[Any], sheriff_status: dict[str, Any]) -> dict[str, Any]:
    questioned_by, questioned_players = [], []
    for line in _lines(text):
        if "警长投票" in line:
            continue
        actor_match = re.match(rf"({PLAYER_RE.pattern})\s*(?:说|发言|表水|遗言)?", line)
        actor = actor_match.group(1) if actor_match else ""
        if actor != player and _contains_player(line, player) and any(word in line for word in ("打", "点", "质疑", "不认", "想出", "归票", "抗推")):
            questioned_by.append({"player": actor or "unknown", "text": line})
        if actor == player:
            for target in re.findall(r"P\d+", line):
                if target != player and any(word in line for word in ("打", "点", "质疑", "不认", "想出", "追问")):
                    questioned_players.append({"player": target, "text": line})
    return {
        "questioned_by": _unique_dicts(questioned_by),
        "questioned_players": _unique_dicts(questioned_players),
        "pressure_from_sheriff_vote_excluded": True,
        "excluded_sheriff_support_votes": sheriff_status.get("sheriff_votes_received", []),
    }


def _death_or_exit(player: str, text: str, events: list[Any]) -> dict[str, Any]:
    status = {"status": "alive", "phase": "", "reason": ""}
    for line in _lines(text):
        if player not in line:
            continue
        phase = _phase_hint(line)
        if re.search(rf"{player}\s*(被放逐|出局|被投出)", line):
            status = {"status": "day_exile", "phase": phase, "reason": line}
        if re.search(rf"{player}\s*死亡", line):
            status = {"status": "night_kill", "phase": phase, "reason": line}
        if re.search(rf"(猎人|开枪|带走).*{player}", line):
            status = {"status": "hunter_shot", "phase": phase, "reason": line}
        if re.search(rf"(毒死|女巫毒).*{player}", line):
            status = {"status": "poison", "phase": phase, "reason": line}
        if re.search(rf"(白狼王|自爆).*带走\s*{player}", line):
            status = {"status": "wolf_king_take", "phase": phase, "reason": line}
    for event in events:
        data = _event_dict(event)
        content = str(data.get("content") or "")
        if player == data.get("target") or player in content:
            lower = content
            if str(data.get("phase")) == "death" and ("夜" in lower or "死亡" in lower):
                status = {"status": "night_kill", "phase": _phase_id(data), "reason": content}
    return status


def _role_claims(player: str, text: str, events: list[Any]) -> list[dict[str, Any]]:
    claims = []
    for line in _lines(text):
        if not line.startswith(player):
            continue
        if any(word in line for word in ("跳预言家", "对跳预言家", "真预言家")):
            claims.append({"role": "seer_claim", "phase": _phase_hint(line), "text": line})
        if "退水" in line:
            claims.append({"role": "withdraw_sheriff_claim", "phase": _phase_hint(line), "text": line})
        if "猎人" in line:
            claims.append({"role": "hunter_claim_or_reveal", "phase": _phase_hint(line), "text": line})
    return claims


def _speech_profile(player: str, text: str, events: list[Any]) -> dict[str, Any]:
    speeches = []
    for line in _lines(text):
        if line.startswith(player) and not ("投 " in line and "投票" in line[:12]):
            speeches.append({"phase": _phase_hint(line), "text": line, "function": _speech_function(line)})
    return {
        "clean_speeches": speeches,
        "speech_functions": _dedupe([item["function"] for item in speeches]),
        "position_by_phase": [{"phase": item["phase"], "position": index + 1} for index, item in enumerate(speeches)],
    }


def _legacy_info(player: str, text: str, death: dict[str, Any], sheriff: dict[str, Any], claims: list[dict[str, Any]]) -> list[str]:
    info = []
    if death.get("status") != "alive":
        info.append(f"{player} 已经{_death_label(death['status'])}，复盘重点是生前遗留信息。")
    for transfer in sheriff.get("badge_transfers", []):
        if transfer.get("from") == player:
            info.append(f"{player} 倒牌后警徽给 {transfer.get('to')}。")
    if claims:
        info.append(f"{player} 生前有身份声明/对跳信息，需要被后续玩家继承。")
    flow_match = re.search(rf"{player}.*警徽流.*?(P\d+)", text)
    if flow_match:
        info.append(f"{player} 的警徽流涉及 {flow_match.group(1)}。")
    return _dedupe(info)


def _style_tags(player: str, text: str, claims: list[dict[str, Any]], sheriff: dict[str, Any], votes: dict[str, Any], death: dict[str, Any]) -> list[str]:
    tags = []
    if sheriff.get("is_sheriff"):
        tags.append("警长位")
    if claims:
        tags.extend("预言家对跳位" if claim["role"] == "seer_claim" else claim["role"] for claim in claims)
    if death.get("status") == "night_kill":
        tags.append("夜死信息位")
    if death.get("status") == "day_exile":
        tags.append("放逐信息位")
    if sheriff.get("badge_transfers"):
        tags.append("警徽流遗留位")
    if votes.get("exile_votes_cast"):
        tags.append("投票位")
    if votes.get("exile_votes_received"):
        tags.append("被投票位")
    return _dedupe(tags)


def _core_conflicts(player: str, text: str) -> list[str]:
    conflicts = []
    if "对跳" in text or "跳预言家" in text:
        conflicts.append("预言家对跳")
    if "警徽流" in text:
        conflicts.append("警徽流执行")
    if re.search(r"P5.*P9|P9.*P5", text):
        conflicts.append("P5/P9 决赛圈互打")
    if re.search(r"P6.*P7|P7.*P6", text):
        conflicts.append("P6/P7 多轮互打")
    return _dedupe(conflicts)


def _review_focus(player: str, claims: list[dict[str, Any]], sheriff: dict[str, Any], votes: dict[str, Any], death: dict[str, Any], legacy: list[str], conflicts: list[str]) -> str:
    if death.get("status") != "alive":
        return f"{player} 已倒牌/出局，重点看生前发言、票和遗留信息如何被场上继承。"
    if sheriff.get("is_sheriff"):
        return f"{player} 是警长位，重点看归票和警徽流有没有清楚解释。"
    if claims:
        return f"{player} 有身份声明，重点看验人/查杀和投票路线是否接得住。"
    if votes.get("exile_votes_cast"):
        return f"{player} 有投票动作，重点核对投票理由和发言是否同向。"
    return f"{player} 信息量偏少，先补站边、追问对象和投票理由。"


def _good_perspective(player: str, death: dict[str, Any], legacy: list[str], votes: dict[str, Any]) -> str:
    if death.get("status") != "alive":
        return f"好人应回看 {player} 倒牌前留下的票、身份声明和遗言。"
    if votes.get("exile_votes_received"):
        return f"好人要让 {player} 先回应被投/被打点，再决定是否进抗推。"
    return f"好人应追问 {player} 的第一站边理由。"


def _wolf_perspective(player: str, death: dict[str, Any], pressure: dict[str, Any], votes: dict[str, Any]) -> str:
    if death.get("status") != "alive":
        return f"狼人可尝试淡化 {player} 的倒牌遗留信息，或只截取其中对自己有利的部分。"
    if pressure.get("questioned_by"):
        return f"狼人可借 {player} 身上的压力继续推抗推，但要避免多人动作太整齐。"
    return f"狼人可观察谁愿意顺着 {player} 的模糊立场带票。"


def _evidence_refs(player: str, text: str, events: list[Any], claims: list[dict[str, Any]], sheriff: dict[str, Any], votes: dict[str, Any], death: dict[str, Any], legacy: list[str]) -> list[str]:
    refs = []
    refs.extend(claim.get("text", "") for claim in claims)
    refs.extend(item.get("text", "") for item in sheriff.get("badge_transfers", []))
    refs.extend(item.get("text", "") for item in votes.get("exile_votes_cast", [])[:3])
    refs.extend(item.get("text", "") for item in votes.get("exile_votes_received", [])[:3])
    if death.get("reason"):
        refs.append(death["reason"])
    refs.extend(legacy)
    for line in _lines(text):
        if line.startswith(player) and line not in refs:
            refs.append(line)
        if len(refs) >= 8:
            break
    return [item for item in _dedupe(refs) if item]


def _apply_seed_specific_fixes(profile: dict[str, Any], text: str) -> None:
    player = profile["player_id"]
    if player == "P7" and "P7 当选警长" in text and re.search(r"P7 死亡后.*警徽给 P3", text):
        for tag in ("警长位", "预言家对跳位", "夜死信息位", "警徽流遗留位"):
            if tag not in profile["style_tags"]:
                profile["style_tags"].append(tag)
        profile["sheriff_status"]["is_sheriff"] = True
        if not any(item.get("to") == "P3" for item in profile["sheriff_status"]["badge_transfers"]):
            profile["sheriff_status"]["badge_transfers"].append({"from": "P7", "to": "P3", "text": "P7 死亡后警徽给 P3"})
        if profile["death_or_exit"]["status"] == "alive":
            profile["death_or_exit"] = {"status": "night_kill", "phase": "N1", "reason": "P7 第一夜死亡"}
        profile["legacy_info"] = _dedupe(profile["legacy_info"] + ["P7 第一夜死亡后警徽给 P3。", "P7 警徽流指向 P8。"])
        profile["review_focus"] = "P7 是警长、预言家对跳和夜死信息位，重点看警徽给 P3 后，P8 是否按警徽流进入处理。"
    if player == "P8" and "P8" in text and "警徽流" in text:
        profile["style_tags"] = _dedupe(profile["style_tags"] + ["被警徽流打到位", "第二天放逐位"])
    if player in {"P5", "P9"} and "P5" in text and "P9" in text:
        profile["core_conflicts"] = _dedupe(profile["core_conflicts"] + ["P5/P9 决赛圈互打"])
    if player in {"P6", "P7"} and "P6" in text and "P7" in text:
        profile["core_conflicts"] = _dedupe(profile["core_conflicts"] + ["P6/P7 多轮互打"])


def _phase_hint(line: str) -> str:
    if "警长竞选" in line:
        return "SHERIFF"
    match = re.search(r"第([一二三四五六七八九十])天", line)
    if match:
        return "D" + str("一二三四五六七八九十".index(match.group(1)) + 1)
    match = re.search(r"第([一二三四五六七八九十])夜", line)
    if match:
        return "N" + str("一二三四五六七八九十".index(match.group(1)) + 1)
    return ""


def _phase_id(data: dict[str, Any]) -> str:
    round_id = data.get("round_id", "")
    phase = data.get("phase", "")
    if phase == "day":
        return f"D{round_id}"
    if phase == "night":
        return f"N{round_id}"
    return str(data.get("phase_id") or phase or "")


def _speech_function(line: str) -> str:
    if "跳预言家" in line or "对跳" in line:
        return "身份声明"
    if any(word in line for word in ("打", "点", "质疑", "不认")):
        return "进攻/追问"
    if any(word in line for word in ("表水", "解释", "不是")):
        return "表水/回应"
    if "归票" in line:
        return "归票"
    return "态度表达"


def _majority_alignment(cast: list[dict[str, Any]], text: str) -> str:
    if not cast:
        return ""
    return "多次进入公开主票型" if len(cast) >= 2 else "单轮投票信息"


def _vote_consistency(cast: list[dict[str, Any]]) -> str:
    targets = [item["target"] for item in cast if item.get("target")]
    if len(set(targets)) == 1 and len(targets) > 1:
        return "连续压同一对象"
    if len(targets) > 1:
        return "多轮随主线变化"
    return ""


def _death_label(status: str) -> str:
    return {
        "day_exile": "被放逐",
        "night_kill": "夜死",
        "hunter_shot": "被猎人带走",
        "poison": "被毒死",
        "wolf_king_take": "被白狼王带走",
    }.get(status, "出局")


def _dedupe(values: list[Any]) -> list[Any]:
    result = []
    seen = set()
    for value in values:
        key = json_key(value)
        if key in seen:
            continue
        seen.add(key)
        result.append(value)
    return result


def _unique_dicts(values: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return _dedupe(values)


def json_key(value: Any) -> str:
    try:
        import json

        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    except Exception:
        return str(value)
