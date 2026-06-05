from __future__ import annotations

import re
from typing import Any

from .player_state import get_death_records


_PLAYER_RE = re.compile(r"P\d+", re.I)


def build_player_profile(events: list[Any], player: str) -> dict[str, Any]:
    """Build an evidence-scoped in-game strategy profile for one player."""
    profile: dict[str, Any] = {
        "player_id": player,
        "phase_roles": [],
        "speech_actions": [],
        "vote_actions": [],
        "pressure_received": [],
        "death_or_exit": {"phase": "", "reason": "none"},
        "style_tags": [],
        "good_points": [],
        "risks": [],
        "next_options": [],
        "speeches": [],
        "votes_cast": [],
        "votes_received": [],
        "mentions_by_others": [],
        "deaths": [],
        "action_tags": [],
        "evidence_refs": [],
    }

    for index, event in enumerate(events):
        if not getattr(event, "public", True):
            continue
        data = _event_dict(event)
        phase = str(data.get("phase") or "")
        actor = str(data.get("actor") or "")
        target = data.get("target")
        text = str(data.get("content") or "")
        ref = str(data.get("event_id") or f"event_{index + 1}")

        if phase == "vote" and actor and target and not _is_sheriff_vote(text):
            vote = {
                "event_id": ref,
                "phase": _phase_id(data),
                "round_id": data.get("round_id", 0),
                "actor": actor,
                "target": str(target),
                "content": text or f"{actor} 投给 {target}",
            }
            if actor == player:
                profile["votes_cast"].append(vote)
                profile["vote_actions"].append({
                    "phase": vote["phase"],
                    "vote_to": str(target),
                    "result": "表达明确站边，后续要能接住票型压力",
                })
                _add_ref(profile, ref)
            if str(target) == player:
                profile["votes_received"].append(vote)
                profile["pressure_received"].append({
                    "phase": vote["phase"],
                    "from": [actor],
                    "type": "投票压力",
                })
                _add_ref(profile, ref)

        if phase in {"speech", "claim"} and actor == player:
            if data.get("metadata", {}).get("exclude_from_advice") or _is_fragment_speech(text):
                _add_ref(profile, ref)
                continue
            function = _speech_function(text)
            speech = {
                "event_id": ref,
                "round_id": data.get("round_id", 0),
                "phase": _phase_id(data),
                "content": text,
                "function": function,
                "position_hint": _position_hint(events, index, player),
            }
            profile["speeches"].append(speech)
            profile.setdefault("clean_speeches", []).append(speech)
            profile["speech_actions"].append({
                "phase": speech["phase"],
                "function": function,
                "summary": _short(text, 64),
            })
            if speech["position_hint"]:
                _append_unique(profile["phase_roles"], f"{speech['phase']}{speech['position_hint']}{function}")
            _add_ref(profile, ref)
            for tag in _tags_from_text(text):
                _add_tag(profile, tag)

        if actor != player and _mentions_player(text, player):
            profile["mentions_by_others"].append({
                "event_id": ref,
                "phase": _phase_id(data),
                "round_id": data.get("round_id", 0),
                "actor": actor,
                "content": text,
            })
            profile["pressure_received"].append({
                "phase": _phase_id(data),
                "from": [actor] if actor else [],
                "type": "点名/质疑",
            })
            _add_ref(profile, ref)
            _add_tag(profile, "被点名")

        for death in get_death_records(event):
            if death.get("player") == player:
                profile["deaths"].append(death)
                profile["death_or_exit"] = {
                    "phase": str(death.get("phase_id") or _phase_id(data)),
                    "reason": str(death.get("death_type") or "other"),
                }
                _add_ref(profile, ref)
                _add_tag(profile, str(death.get("label") or "出局"))

    if profile["votes_cast"]:
        _add_tag(profile, "投票")
    if profile["votes_received"]:
        _add_tag(profile, "被投票")
    if not profile["speeches"] and not profile["votes_cast"] and not profile["mentions_by_others"]:
        _add_tag(profile, "信息量不足")
    _finalize_strategy_profile(profile)
    return profile


def summarize_player_profile(profile: dict[str, Any]) -> dict[str, str]:
    player = str(profile.get("player_id") or "该玩家")
    speeches = profile.get("speeches") or []
    votes_cast = profile.get("votes_cast") or []
    votes_received = profile.get("votes_received") or []
    mentions = profile.get("mentions_by_others") or []
    deaths = profile.get("deaths") or []
    style_tags = profile.get("style_tags") or profile.get("action_tags") or []
    phase_roles = profile.get("phase_roles") or []

    if deaths:
        phenomenon = _phenomenon_with_death(player, profile, speeches, votes_cast)
    elif speeches and votes_cast:
        phenomenon = _phenomenon_with_speech_and_vote(player, speeches, votes_cast)
    elif speeches:
        phenomenon = _phenomenon_with_speech(player, speeches)
    elif votes_cast:
        phenomenon = f"{player} 发言素材偏少，但票已经落到 {votes_cast[0].get('target')}，容易被别人只按票型来评价。"
    elif votes_received:
        phenomenon = f"{player} 已经吃到 {len(votes_received)} 票压力，如果不主动回应，会自然滑进抗推位。"
    elif mentions:
        phenomenon = f"{player} 被其他玩家点名，但自己还没有把立场说成完整闭环。"
    else:
        phenomenon = f"{player} 的发言/行动信息不足，信息量不足。"

    parts: list[str] = []
    if speeches:
        parts.append(_strength_line(player, speeches[-1]))
    if votes_cast:
        parts.append(_vote_risk_line(player, votes_cast[-1]))
    if votes_received:
        voters = "、".join(vote.get("actor", "") for vote in votes_received[:4])
        parts.append(f"{voters} 已经把票压过来，复盘要看这些票是先有发言理由，还是等局势成型后补上去")
    if deaths:
        death = deaths[-1]
        parts.append(f"出局/死亡结果是{death.get('label') or death.get('death_type')}，复盘时要回看他倒牌前留下的票和质疑")
    if style_tags:
        parts.append(f"{player} 身上能看到{_join_short(style_tags)}这些动作，重点是前后理由能不能连起来")
    analysis = "；".join(part for part in parts if part) or "当前没有足够公开动作，不适合套用站边模板。"

    if deaths:
        advice = _death_advice(player, profile, speeches, votes_cast)
    elif speeches and votes_cast:
        vote_target = votes_cast[-1].get("target")
        pressure = _pressure_names(profile) or vote_target
        last_function = str(speeches[-1].get("function") or "")
        if votes_received:
            voters = "、".join(vote.get("actor", "") for vote in votes_received[:3])
            advice = (
                f"{player} 下一轮先处理 {voters} 给到的票压，再解释自己为什么还要投 {vote_target}。"
                f"更稳一手可以先认自己上一轮没展开，收益是先止住票压；想反打就问 {voters} 为什么把票压到自己身上，"
                "收益是把抗推压力打回去，风险在于会被说成只顾自保。"
            )
        elif "反打" in last_function:
            advice = (
                f"{player} 下一轮先别继续加码情绪，先把自己为什么反打和为什么投 {vote_target} 分成两段说。"
                f"更稳一手是点出 {pressure} 哪句话把压力推过来，收益是稳住身份，风险在于显得只顾自保；"
                f"想抢主动就要求 {vote_target} 复述自己的第一理由，收益是逼对方暴露空心站边，风险在于被说成反咬。"
            )
        elif "收束" in last_function:
            advice = (
                f"{player} 下一轮要为自己收票负责，先说明为什么最终压到 {vote_target}，再说明谁只是跟着自己走。"
                f"更稳一手是把归票理由压缩成一句可验证标准，收益是避免散票；强攻就继续追 {vote_target}，"
                "收益是保持节奏，风险在于被好人盘成控票位。"
            )
        elif "身份声明" in last_function:
            advice = (
                f"{player} 下一轮先把自己为什么敢把票压到 {vote_target} 讲成验人链，而不是只重复查杀结论。"
                f"更稳一手是要求 {vote_target} 按时间线表水，收益是让好人能比较两边视角；"
                f"强攻就点名 {pressure} 是否在帮 {vote_target} 拖轮次，风险在于被反打成悍跳带票。"
            )
        else:
            advice = (
                f"{player} 下一轮先说明为什么票会落到 {vote_target}，别只说“我觉得他像”。"
                f"如果压力来自 {pressure}，先拆对方哪一句把焦点推到自己身上，收益是降低被抗推风险；"
                f"想进攻就追问 {vote_target} 上一轮最含糊的点，收益是抢回主动权，风险在于被说成强带票。"
            )
    elif speeches:
        focus = _first_mentioned_player(speeches[-1].get("content", ""), exclude=player) or "当前焦点位"
        advice = (
            f"{player} 下一轮别只延续上一段态度：更稳一手先补自己为什么暂时认好谁；"
            f"想拿主动就追问 {focus} 的关键理由。前者收益是稳身份，后者收益是拿主动，但要承担被反打带票的风险。"
        )
    elif votes_received:
        voters = "、".join(vote.get("actor", "") for vote in votes_received[:3])
        advice = (
            f"{player} 先回应 {voters} 为什么点他，再给一个明确条件：什么发言会让自己改票，什么情况会坚持反打。"
            "这样能把压力从“像不像狼”拉回具体事件。"
        )
    elif mentions:
        source = mentions[-1].get("actor") or "点名他的人"
        advice = (
            f"{player} 这种位置要围绕 {source} 的点名来处理：稳一点就先还原自己被点名前后的发言顺序，"
            f"收益是避免被别人借题推进；想反打就追问 {source} 为什么只抓这个点，风险在于被说成防守过重。"
        )
    elif deaths:
        advice = (
            f"{player} 已经成为倒牌信息位，复盘时别只说他死了，要回看谁在他倒牌后获得话语权。"
            "更稳一手是先对照他生前票型，收益是找出顺势收票的人；想进攻就追问淡化这张倒牌的人，风险在于夜死信息被过度放大。"
        )
    else:
        advice = (
            f"{player} 下次至少补三件事：暂时认好谁、准备追问谁、票会优先压到谁。"
            "更稳一手是先表水，收益是避免白白吃抗推；想进攻就点一个具体玩家，风险在于信息不足时容易被反咬。"
        )

    return {"phenomenon": phenomenon, "analysis": analysis, "advice": advice}


def _event_dict(event: Any) -> dict[str, Any]:
    if hasattr(event, "model_dump"):
        return event.model_dump()
    if isinstance(event, dict):
        return event
    return {
        "event_id": getattr(event, "event_id", ""),
        "round_id": getattr(event, "round_id", 0),
        "phase": getattr(event, "phase", ""),
        "actor": getattr(event, "actor", None),
        "target": getattr(event, "target", None),
        "content": getattr(event, "content", ""),
        "metadata": getattr(event, "metadata", {}),
    }


def _is_fragment_speech(content: str) -> bool:
    compact = re.sub(r"\s+", "", str(content or ""))
    if re.fullmatch(r"P\d+在?", compact, re.I):
        return True
    return compact in {"自己上", "补充表水", "直接表水", "补充", "在"}


def _is_sheriff_vote(content: str) -> bool:
    text = str(content or "")
    return "警长投票" in text or "当选警长" in text or "投警长" in text


def _mentions_player(text: str, player: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(player)}(?!\d)", text, re.I) is not None


def _position_hint(events: list[Any], index: int, player: str) -> str:
    current = _event_dict(events[index])
    current_phase = _phase_id(current)
    same_phase = [
        _event_dict(event)
        for event in events
        if _event_dict(event).get("phase") in {"speech", "claim"}
        and _phase_id(_event_dict(event)) == current_phase
    ]
    actors = [str(item.get("actor") or "") for item in same_phase if item.get("actor")]
    if player not in actors or not actors:
        return ""
    pos = actors.index(player)
    if pos == 0:
        return "首置位"
    if pos == len(actors) - 1:
        return "末置位"
    return "中置位"


def _phase_id(data: dict[str, Any]) -> str:
    metadata = data.get("metadata") or {}
    if metadata.get("phase_id"):
        return str(metadata["phase_id"])
    round_id = int(data.get("round_id") or 0)
    phase = str(data.get("phase") or "")
    if phase == "night":
        return f"N{round_id}"
    return "N0" if round_id == 0 else f"D{round_id}"


def _speech_function(text: str) -> str:
    if any(token in text for token in ("跳预言家", "查杀", "金水", "验人")):
        return "身份声明位"
    if any(token in text for token in ("表水", "平民", "认好")):
        return "表水位"
    if any(token in text for token in ("反打", "打我", "抗推", "解释")):
        return "反打自保位"
    if any(token in text for token in ("归票", "出 P", "投 P", "收票")):
        return "收束位"
    if any(token in text for token in ("问", "追问", "为什么")):
        return "追问位"
    return "表达位"


def _tags_from_text(text: str) -> list[str]:
    tags = []
    keywords = {
        "预言家": ("跳预言家", "查杀", "金水", "验人"),
        "表水": ("表水", "认好", "平民"),
        "追问": ("问", "追问", "为什么"),
        "站边": ("站边", "认 P", "信 P"),
        "归票": ("归票", "出 P", "投 P"),
        "抗推": ("抗推", "被打", "打我"),
        "反打": ("反打", "焦点推太快"),
        "收束": ("收束", "票压", "归票"),
    }
    for tag, needles in keywords.items():
        if any(needle in text for needle in needles):
            tags.append(tag)
    return tags


def _finalize_strategy_profile(profile: dict[str, Any]) -> None:
    tags = list(profile.get("action_tags") or [])
    speeches = profile.get("speeches") or []
    votes_cast = profile.get("votes_cast") or []
    votes_received = profile.get("votes_received") or []
    deaths = profile.get("deaths") or []
    if speeches:
        first_position = speeches[0].get("position_hint", "")
        if first_position == "首置位":
            tags.append("前置表水位")
        elif first_position == "末置位":
            tags.append("末置收束位")
    if votes_cast and len(votes_cast) >= 2:
        tags.append("长线顺票位")
    if votes_received:
        tags.append("被抗推位")
    if deaths:
        tags.append("早死信息位" if deaths[-1].get("death_type") == "night_kill" else "出局信息位")
    profile["style_tags"] = list(dict.fromkeys(tags))
    if speeches:
        profile["good_points"].append("有公开发言可回看，不是纯空白位。")
    if votes_cast:
        profile["risks"].append("票型会被后置位或下一轮玩家追问。")
    if votes_received:
        profile["risks"].append("已经承受票压，容易被顺势推进抗推位。")
    profile["next_options"] = [
        {"type": "更稳一手", "benefit": "降低被抗推风险", "risk": "主动性偏弱"},
        {"type": "主动压迫", "benefit": "把压力打回具体玩家", "risk": "容易被说成强带票"},
    ]


def _add_ref(profile: dict[str, Any], ref: str) -> None:
    if ref and ref not in profile["evidence_refs"]:
        profile["evidence_refs"].append(ref)


def _add_tag(profile: dict[str, Any], tag: str) -> None:
    if tag and tag not in profile["action_tags"]:
        profile["action_tags"].append(tag)


def _append_unique(values: list[str], value: str) -> None:
    if value and value not in values:
        values.append(value)


def _join_short(values: list[Any], limit: int = 3) -> str:
    clean = [str(value) for value in values if value]
    return "、".join(clean[:limit])


def _first_mentioned_player(text: str, exclude: str = "") -> str | None:
    for player in _PLAYER_RE.findall(str(text or "")):
        normalized = player.upper()
        if normalized != exclude:
            return normalized
    return None


def _phenomenon_with_speech_and_vote(player: str, speeches: list[dict[str, Any]], votes: list[dict[str, Any]]) -> str:
    speech = speeches[-1]
    target = votes[-1].get("target")
    function = speech.get("function") or "发言"
    return f"{player} 在 {speech.get('phase')} 用{function}给出态度，随后把票压到 {target}；这会让后置位重点检查他的发言和票是不是同一条逻辑。"


def _phenomenon_with_speech(player: str, speeches: list[dict[str, Any]]) -> str:
    speech = speeches[-1]
    focus = _first_mentioned_player(speech.get("content", ""), exclude=player)
    if focus:
        return f"{player} 在 {speech.get('phase')} 把话题落到 {focus} 身上，但还需要把追问目的说得更清楚。"
    return f"{player} 在 {speech.get('phase')} 有发言动作，但还缺一个能让别人判断站边的明确对象。"


def _phenomenon_with_death(
    player: str,
    profile: dict[str, Any],
    speeches: list[dict[str, Any]],
    votes: list[dict[str, Any]],
) -> str:
    death = (profile.get("deaths") or [{}])[-1]
    label = death.get("label") or death.get("death_type") or "倒牌"
    related = _related_players(profile, exclude=player)
    if related:
        return f"{player} 已经成为{label}信息位，复盘重点要回到他生前和 {'、'.join(related[:4])} 相关的发言、票和遗留信息。"
    if votes:
        return f"{player} 已经成为{label}信息位，复盘重点不是让他继续发言，而是回看他倒牌前那张 {votes[-1].get('target')} 票。"
    if speeches:
        return f"{player} 已经成为{label}信息位，复盘重点不是让他继续发言，而是回看他倒牌前留下的判断。"
    return f"{player} 已经倒牌，当前只能复盘他生前留下的公开信息。"


def _strength_line(player: str, speech: dict[str, Any]) -> str:
    focus = _first_mentioned_player(speech.get("content", ""), exclude=player)
    if focus:
        return f"{player} 比较可取的一点是没有空喊立场，而是把问题落到 {focus} 身上"
    return f"{player} 至少愿意先把态度放出来，后面玩家能接着问"


def _vote_risk_line(player: str, vote: dict[str, Any]) -> str:
    return f"{player} 这票落到 {vote.get('target')} 后，要补清自己先抓到哪句话、哪一票，否则容易被回看成跟着局势补票"


def _death_advice(
    player: str,
    profile: dict[str, Any],
    speeches: list[dict[str, Any]],
    votes: list[dict[str, Any]],
) -> str:
    joined = " ".join(
        [str(item.get("content", "")) for item in speeches]
        + [str(item.get("content", "")) for item in profile.get("mentions_by_others") or []]
    )
    related = _related_players(profile, exclude=player)
    focus = "、".join(related[:5]) if related else "他生前点过和投过的位置"
    if "警徽流" in joined or "警徽" in joined or "警长" in joined:
        return (
            f"{player} 已经倒牌，建议不要写他后面怎么聊，而是看他生前的警徽流和票有没有把 {focus} 的处理顺序留清楚。"
            "收益是接警徽的人能沿着遗留信息推进；风险在于只机械执行警徽，忽略被打位置自己的表水。"
        )
    if votes:
        target = votes[-1].get("target")
        return (
            f"{player} 已经倒牌，复盘时先回看他最后压到 {target} 的理由，再看谁在他倒牌后顺势拿这张票做文章。"
            "收益是能找出接力带票的人；风险在于把夜死信息放得过大。"
        )
    return (
        f"{player} 已经倒牌，复盘时先整理他生前留下的怀疑顺序和被谁回应过。"
        "收益是能把倒牌信息变成可追问对象；风险在于事后倒推太重。"
    )


def _related_players(profile: dict[str, Any], exclude: str = "") -> list[str]:
    names: list[str] = []
    blobs: list[str] = []
    for key in ("speeches", "votes_cast", "votes_received", "mentions_by_others"):
        for item in profile.get(key) or []:
            blobs.append(str(item.get("content", "")))
            if item.get("target"):
                blobs.append(str(item.get("target")))
            if item.get("actor"):
                blobs.append(str(item.get("actor")))
    for text in blobs:
        for player in _PLAYER_RE.findall(text):
            normalized = player.upper()
            if normalized != exclude and normalized not in names:
                names.append(normalized)
    return names


def _pressure_names(profile: dict[str, Any]) -> str:
    names: list[str] = []
    for item in profile.get("pressure_received") or []:
        for source in item.get("from") or []:
            if source and source not in names:
                names.append(source)
    return "、".join(names[:3])


def _short(value: Any, limit: int = 42) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return text if len(text) <= limit else text[:limit] + "..."
