from __future__ import annotations

import json
from typing import Any

from .llm_client import LLMClient
from .schema import GameConfig, GameEvent


SYSTEM_PROMPT = (
    "你是 WolfLens 狼人杀复盘助手。根据公开对局文本，输出 selected_player 的个人建议、"
    "好人阵营建议、狼人阵营建议和复盘总结。必须使用严格 JSON；字段使用 phenomenon、"
    "analysis、advice；禁止使用 cause；不要输出绝对身份定论。"
)
REQUIRED_BLOCKS = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
FORBIDDEN_SHERIFF_TERMS = ("警徽流", "上警", "警下", "警长归票", "警徽归属")


def build_review_prompt(config: GameConfig, events: list[GameEvent], selected_player: str) -> str:
    public_text = "\n".join(
        f"{event.event_id} · {event.phase} · {event.actor or '系统'}：{event.content or event.source_text}"
        for event in events
    )
    return (
        "【任务】生成 WolfLens 复盘建议。\n"
        f"【players】{','.join(config.players)}\n"
        f"【board_config】{len(config.players)}人局\n"
        f"【win_condition】{'屠边' if config.win_condition == 'kill_side' else '屠城'}\n"
        f"【has_sheriff】{'有' if config.has_sheriff else '无'}\n"
        f"【selected_player】{selected_player}\n"
        "【输出要求】严格 JSON；依次输出个人建议、好人阵营建议、狼人阵营建议、复盘总结。\n\n"
        f"【对局文本】\n{public_text}"
    )


def validate_review_answer(answer: dict[str, Any], config: GameConfig) -> list[str]:
    issues: list[str] = []
    text = json.dumps(answer, ensure_ascii=False)
    if '"cause"' in text:
        issues.append("禁止出现 cause 字段")
    for name in REQUIRED_BLOCKS:
        block = answer.get(name)
        if not isinstance(block, dict):
            issues.append(f"缺少 {name}")
            continue
        for field in ("phenomenon", "analysis", "advice", "evidence_refs"):
            if not block.get(field):
                issues.append(f"{name}.{field} 为空")
    if not config.has_sheriff and any(term in text for term in FORBIDDEN_SHERIFF_TERMS):
        issues.append("无警长样本出现警长专属话术")
    return issues


def generate_review_preview(
    config: GameConfig,
    events: list[GameEvent],
    selected_player: str,
    llm_client: LLMClient | None = None,
) -> dict[str, Any]:
    client = llm_client or LLMClient()
    status = client.status()
    if not client.local_adapter_available:
        return {"status": "unavailable", "issues": [status.get("fallback_reason") or "本地 adapter 未启用"], "output": None}
    output = client.chat_sft_review_json(SYSTEM_PROMPT, build_review_prompt(config, events, selected_player))
    if output is None:
        return {"status": "invalid_json", "issues": ["adapter 未返回可解析 JSON"], "output": None}
    issues = validate_review_answer(output, config)
    return {"status": "completed" if not issues else "invalid_schema", "issues": issues, "output": output}
