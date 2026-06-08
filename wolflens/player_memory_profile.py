from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any


SAMPLE_WARNING_ZH = "样本较少，画像只作参考。"
PROFILE_BOUNDARY_ZH = "历史画像只用于复盘风格参考，不直接参与本局身份判断。"


ACTION_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("站边", ("站边", "认", "保")),
    ("冲锋", ("冲锋", "强推", "猛踩")),
    ("跟票", ("跟票", "跟主票", "随票")),
    ("抗推", ("抗推", "被推", "出局", "放逐")),
    ("归票", ("归票", "带票")),
    ("表水", ("表水", "自证", "解释自己")),
    ("夜死信息位", ("夜死", "刀口", "死亡")),
    ("决赛圈发言", ("决赛圈", "最后一轮")),
]

SPEECH_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("偏强势", ("强推", "归票", "必须出", "锁票")),
    ("观望", ("先听", "再看", "保留", "观望")),
    ("容易打太极", ("两边都", "不好说", "都可能")),
    ("喜欢追问", ("为什么", "理由", "解释", "问")),
    ("喜欢补票", ("补票",)),
    ("表水不足", ("没解释", "未说明", "没有说明", "表水不足")),
]

VOTE_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("跟主票型", ("跟票", "主票", "归票")),
    ("外置位投票", ("外置位", "外置")),
    ("倒钩", ("倒钩", "踩队友")),
    ("冲锋", ("冲锋", "强推")),
    ("犹豫", ("弃票", "犹豫", "观望")),
    ("票型不连贯", ("票型不连贯", "换票", "改票")),
]

RISK_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("容易被打成抗推", ("抗推", "被推", "被打")),
    ("发言太软", ("发言太软", "太软", "没力度")),
    ("票型不连贯", ("票型不连贯", "换票", "改票")),
    ("怀疑铺得太宽", ("铺狼坑", "怀疑太多", "打太宽")),
    ("表水不足", ("表水不足", "没解释", "未说明")),
]


def rebuild_profiles_from_games(games: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Build exact-name player style profiles from saved local games.

    The profile is a descriptive replay aid only. It does not produce role reads
    or scores that can feed the current-game identity analysis.
    """

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for game in games:
        for player in _player_names(game):
            grouped[player].append(game)

    profiles = {
        player_name: _build_player_profile(player_name, player_games)
        for player_name, player_games in grouped.items()
    }
    return dict(sorted(profiles.items(), key=lambda item: item[0]))


def _build_player_profile(player_name: str, games: list[dict[str, Any]]) -> dict[str, Any]:
    action_counts: Counter[str] = Counter()
    speech_counts: Counter[str] = Counter()
    vote_counts: Counter[str] = Counter()
    risk_counts: Counter[str] = Counter()
    evidence_refs: list[dict[str, Any]] = []
    representative_evidence: list[dict[str, str]] = []

    for game in games:
        game_id = str(game.get("game_id", ""))
        player_events = _player_owned_events(game, player_name)
        actor_events = [event for event in player_events if str(event.get("actor") or "") == player_name]
        target_or_eval_events = [event for event in player_events if event not in actor_events]
        actor_text = _collect_player_text(actor_events)
        target_text = _collect_player_text(target_or_eval_events)
        risk_text = "\n".join([actor_text, target_text])
        if _strict_seer_claim(actor_events, player_name):
            action_counts["跳预言家"] += 1
        for label, keywords in ACTION_KEYWORDS:
            if _contains_any(actor_text, keywords):
                action_counts[label] += 1
        for label, keywords in SPEECH_KEYWORDS:
            if _contains_any(actor_text, keywords):
                speech_counts[label] += 1
        for label, keywords in VOTE_KEYWORDS:
            if _contains_any(actor_text, keywords):
                vote_counts[label] += 1
        for label, keywords in RISK_KEYWORDS:
            if _contains_any(risk_text, keywords):
                risk_counts[label] += 1

        for event in player_events[:3]:
            event_id = str(event.get("event_id", ""))
            evidence_refs.append(
                {
                    "game_id": game_id,
                    "evidence_ids": [event_id],
                    "visibility_scope": "all_events",
                    "visible_through_phase": None,
                }
            )
            representative_evidence.append(
                {
                    "game_id": game_id,
                    "event_id": event_id,
                    "text": _natural_evidence_text(event, player_name),
                }
            )

    appearance_count = len({str(game.get("game_id", "")) for game in games})
    label_limit = 4 if appearance_count < 3 else 6
    common_actions = _top_labels(action_counts, limit=label_limit)
    speech_style = _top_labels(speech_counts, limit=label_limit)
    voting_style = _top_labels(vote_counts, limit=label_limit)
    common_risks = _top_labels(risk_counts, limit=label_limit)
    common_actions, speech_style, voting_style, common_risks = _prune_contradictions(
        common_actions,
        speech_style,
        voting_style,
        common_risks,
        total_limit=label_limit,
    )

    profile = {
        "profile_type": "long_term_player_style",
        "player_name": player_name,
        "appearance_count": appearance_count,
        "appearances": appearance_count,
        "game_ids": [str(game.get("game_id", "")) for game in games],
        "common_actions": common_actions,
        "speech_style": speech_style,
        "voting_style": voting_style,
        "common_risks": common_risks,
        "style_summary": _summary_text(player_name, appearance_count, common_actions, speech_style, voting_style, common_risks),
        "recommended_advice": _advice_text(speech_style, voting_style, common_risks),
        "sample_warning": SAMPLE_WARNING_ZH if appearance_count < 3 else "",
        "boundary_note": PROFILE_BOUNDARY_ZH,
        "source_games": [str(game.get("game_id", "")) for game in games],
        "supporting_game_ids": [str(game.get("game_id", "")) for game in games],
        "evidence_refs": evidence_refs[:24],
        "representative_evidence": _dedupe_representative_evidence(representative_evidence, limit=3),
        "last_updated": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    # Backward-compatible observed pattern cards for the existing memory UI.
    profile["observed_patterns"] = [
        {
            "pattern": label,
            "game_ids": profile["game_ids"],
            "evidence_ids": _evidence_ids_for_profile(evidence_refs),
            "evidence_refs": evidence_refs[:8],
        }
        for label in common_actions + speech_style + voting_style + common_risks
    ][:12]
    return profile


def _player_names(game: dict[str, Any]) -> list[str]:
    players = game.get("players", [])
    if not isinstance(players, list):
        return []
    names: list[str] = []
    for player in players:
        if isinstance(player, str):
            name = player
        elif isinstance(player, dict):
            name = str(player.get("player_name") or player.get("name") or "")
        else:
            name = ""
        if name and name not in names:
            names.append(name)
    return names


def _player_owned_events(game: dict[str, Any], player_name: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for event in game.get("events", []):
        if not isinstance(event, dict):
            continue
        actor = str(event.get("actor") or "")
        target = str(event.get("target") or "")
        if actor == player_name or target == player_name or _explicit_evaluation_of_player(event, player_name):
            events.append(event)
    return events


def _collect_player_text(events: list[dict[str, Any]]) -> str:
    parts: list[str] = []
    for event in events:
        parts.append(str(event.get("phase", "")))
        parts.append(str(event.get("content", "")))
        parts.append(str(event.get("actor", "")))
        parts.append(str(event.get("target", "")))
    return "\n".join(parts)


def _explicit_evaluation_of_player(event: dict[str, Any], player_name: str) -> bool:
    content = str(event.get("content") or "")
    if player_name not in content:
        return False
    return bool(re.search(rf"(认为|觉得|说|评价|打|踩|保|怀疑|质疑).{{0,12}}{re.escape(player_name)}|{re.escape(player_name)}.{{0,12}}(像狼|像好人|抗推|表水|冲锋|倒钩)", content))


def _strict_seer_claim(events: list[dict[str, Any]], player_name: str) -> bool:
    for event in events:
        actor = str(event.get("actor") or "")
        if actor != player_name:
            continue
        content = str(event.get("content") or "")
        patterns = (
            rf"{re.escape(player_name)}\s*(跳|上警跳|上警对跳|对跳|自称|说自己是|认)\s*预言家",
            rf"{re.escape(player_name)}.{{0,8}}真预言家",
            r"(我|本人)\s*(跳|对跳|自称|是|认)\s*预言家",
            r"(我|本人).{0,8}真预言家",
            r"claim(?:ed|s)?\s+seer",
        )
        if any(re.search(pattern, content, flags=re.IGNORECASE) for pattern in patterns):
            return True
    return False


def _flatten_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_flatten_text(item) for item in value.values())
    if isinstance(value, list):
        return "\n".join(_flatten_text(item) for item in value)
    return str(value)


def _contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(keyword.lower() in lowered for keyword in keywords)


def _top_labels(counter: Counter[str], limit: int = 4) -> list[str]:
    return [label for label, _ in counter.most_common(limit)]


def _prune_contradictions(
    common_actions: list[str],
    speech_style: list[str],
    voting_style: list[str],
    common_risks: list[str],
    *,
    total_limit: int,
) -> tuple[list[str], list[str], list[str], list[str]]:
    if "偏强势" in speech_style and "观望" in speech_style:
        speech_style.remove("观望")
    if "倒钩" in common_actions and "冲锋" in common_actions:
        common_actions.remove("倒钩")
    if "倒钩" in voting_style and "冲锋" in voting_style:
        voting_style.remove("倒钩")
    if "跳预言家" in common_actions:
        common_actions = [item for item in common_actions if item != "预言家对跳位"]
    ordered = common_actions + speech_style + voting_style + common_risks
    allowed = set(ordered[:total_limit])
    return (
        [item for item in common_actions if item in allowed],
        [item for item in speech_style if item in allowed],
        [item for item in voting_style if item in allowed],
        [item for item in common_risks if item in allowed],
    )


def _summary_text(
    player_name: str,
    appearance_count: int,
    common_actions: list[str],
    speech_style: list[str],
    voting_style: list[str],
    common_risks: list[str],
) -> str:
    if appearance_count <= 0:
        return "样本不足，暂不形成稳定画像。"
    if not (common_actions or speech_style or voting_style or common_risks):
        return f"{player_name} 目前保存了 {appearance_count} 局。样本中的可识别行为还不多，暂时只适合作为单局记录查看。"
    if appearance_count < 3:
        tendencies = "、".join((speech_style + voting_style + common_actions + common_risks)[:3]) or "本局倾向还不稳定"
        return (
            f"{player_name} 目前只记录了 {appearance_count} 局，暂时不能形成稳定风格。"
            f"就这局来看，他/她更像是{tendencies}相关的位置；后续如果继续记录，"
            "再看这是长期习惯，还是单局局面造成的选择。"
        )
    action_text = "、".join(common_actions[:3]) or "公开动作还不稳定"
    speech_text = "、".join(speech_style[:2]) or "发言风格暂不稳定"
    vote_text = "、".join(voting_style[:2]) or "投票风格暂不稳定"
    risk_text = "、".join(common_risks[:2]) or "暂未形成稳定风险模式"
    return (
        f"{player_name} 目前保存了 {appearance_count} 局。在已记录对局中，常见身份动作包括 {action_text}；"
        f"发言上更常表现为 {speech_text}；投票上更常表现为 {vote_text}。"
        f"需要留意的复盘风险是：{risk_text}。"
    )


def _advice_text(speech_style: list[str], voting_style: list[str], common_risks: list[str]) -> str:
    advice: list[str] = []
    if "偏强势" in speech_style or "冲锋" in voting_style:
        advice.append("提前表态时补清第一理由和回退条件。")
    if "观望" in speech_style or "犹豫" in voting_style:
        advice.append("保留观察可以，但投票前最好明确最关键的一条证据。")
    if "表水不足" in common_risks or "发言太软" in common_risks:
        advice.append("被质疑时先回应原问题，再补充票型或身份链依据。")
    if "票型不连贯" in common_risks:
        advice.append("换票或外置位投票时，把触发你改变判断的信息说出来。")
    if not advice:
        advice.append("投票前最好把第一理由说清楚，尤其是为什么认这条线、什么情况会改票。样本还少，不要急着给自己定型。")
    return " ".join(advice)


def _evidence_ids_for_profile(evidence_refs: list[dict[str, Any]]) -> list[str]:
    ids: list[str] = []
    for ref in evidence_refs:
        for evidence_id in ref.get("evidence_ids", []):
            if evidence_id and evidence_id not in ids:
                ids.append(evidence_id)
    return ids[:12]


def _natural_evidence_text(event: dict[str, Any], player_name: str) -> str:
    phase = str(event.get("phase") or "事件")
    actor = str(event.get("actor") or "")
    target = str(event.get("target") or "")
    content = str(event.get("content") or "").strip()
    actor_text = f"{actor} " if actor else ""
    target_text = f"指向 {target}，" if target else ""
    if len(content) > 90:
        content = content[:87] + "..."
    return f"{phase}：{actor_text}{target_text}{content}".strip()


def _dedupe_representative_evidence(items: list[dict[str, str]], limit: int) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    result: list[dict[str, str]] = []
    per_game: Counter[str] = Counter()
    for item in items:
        key = (item.get("game_id", ""), item.get("text", ""))
        if key in seen or per_game[item.get("game_id", "")] >= 2:
            continue
        seen.add(key)
        per_game[item.get("game_id", "")] += 1
        result.append(item)
        if len(result) >= limit:
            break
    return result
