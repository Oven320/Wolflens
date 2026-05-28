from __future__ import annotations

from .schema import Language


TEXT: dict[str, dict[str, str]] = {
    "zh": {
        "page_subtitle": "WolfLens 是一个本地优先的社交推理游戏复盘工具。你可以直接粘贴对局文本，它会自动整理事件、提示缺失信息、估计身份倾向，并生成可解释的复盘建议。",
        "language": "语言",
        "mode": "分析模式",
        "player_view": "玩家视角：不使用隐藏身份",
        "omniscient_replay": "上帝视角：使用已提供的最终身份",
        "input_type": "输入类型",
        "natural_text": "自然语言文本",
        "advanced": "YAML / JSON 高级输入",
        "load_example": "加载 6 人狼人杀示例",
        "clear": "清空输入",
        "input_label": "对局文本",
        "placeholder": "例如：6人局，2狼1预言家1女巫2村民。P1跳预言家说查杀P4……",
        "run": "开始分析",
        "report_tab": "复盘报告",
        "missing_tab": "信息缺失",
        "belief_tab": "身份倾向",
        "evidence_tab": "关键证据",
        "counterfactual_tab": "反事实推演",
        "advanced_tab": "高级结构化数据",
        "parse_summary": "解析结果摘要",
        "missing_info": "缺失信息提示",
        "no_result": "粘贴或加载一段对局文本，然后开始分析。",
        "structured_hint": "这些结构化数据主要用于开发者调试，普通复盘可只看前几个标签页。",
        "evidence_details": "证据详情",
        "source_event": "来源事件",
        "original_text": "原文",
        "interpretation": "系统解释",
        "affected_players": "影响玩家",
        "supports": "支持判断",
        "weakens": "削弱判断",
        "uncertainty": "不确定性",
        "view_evidence": "查看依据",
        "unknown_evidence": "未知证据",
        "agent_source": "相关模块",
        "internal_id": "内部编号",
        "agent_status": "系统配置 / Agent 状态",
        "current_model": "当前模型",
        "llm_available": "LLM 可用",
        "enabled_llm_agents": "当前启用的 LLM Agent",
        "fallback_agents": "当前 fallback / 规则模块",
        "not_configured": "未配置，使用本地规则 fallback",
        "yes": "是",
        "no": "否",
        "tom_settings": "ToM 玩家理解水平设置",
        "tom_settings_help": "本工具不会假设所有玩家同等理性。未手动设置时，WolfLens 使用默认 ToM 分布；手动设置后，会按用户指定的玩家理解水平评估策略。",
        "focus_player": "关注玩家",
        "situation_route": "局面识别",
        "mind_states": "玩家心智画像",
        "tom_strategy_eval": "候选策略 ToM 评估",
        "reasoning_level": "思考层级",
        "likely_beliefs": "当前倾向/怀疑对象",
        "persuasion": "说服力",
        "exposure_risk": "暴露风险",
        "misunderstanding_risk": "误解风险",
        "safer_wording": "更稳表达",
    },
    "en": {
        "page_subtitle": "WolfLens is a local-first replay analysis tool for social deduction games. Paste a game log, and it will structure events, detect missing information, estimate role beliefs, and generate an interpretable review report.",
        "language": "Language",
        "mode": "Analysis mode",
        "player_view": "Player view: do not use hidden roles",
        "omniscient_replay": "Omniscient replay: use final roles if provided",
        "input_type": "Input type",
        "natural_text": "Natural language text",
        "advanced": "YAML / JSON advanced input",
        "load_example": "Load 6-player Werewolf sample",
        "clear": "Clear input",
        "input_label": "Game log",
        "placeholder": "Example: 6-player game, 2 wolves, 1 seer, 1 witch, 2 villagers. P1 claimed seer...",
        "run": "Start analysis",
        "report_tab": "Review Report",
        "missing_tab": "Missing Info",
        "belief_tab": "Role Beliefs",
        "evidence_tab": "Key Evidence",
        "counterfactual_tab": "Counterfactuals",
        "advanced_tab": "Structured Data",
        "parse_summary": "Parse Summary",
        "missing_info": "Missing Information",
        "no_result": "Paste or load a game log, then start analysis.",
        "structured_hint": "These structured artifacts are mainly for developer debugging. Most users can stay in the report tabs.",
        "evidence_details": "Evidence Details",
        "source_event": "Source Event",
        "original_text": "Original Text",
        "interpretation": "Interpretation",
        "affected_players": "Affected Players",
        "supports": "Supports",
        "weakens": "Weakens",
        "uncertainty": "Uncertainty",
        "view_evidence": "View Evidence",
        "unknown_evidence": "Unknown evidence",
        "agent_source": "Related Modules",
        "internal_id": "Internal ID",
        "agent_status": "System Config / Agent Status",
        "current_model": "Current model",
        "llm_available": "LLM available",
        "enabled_llm_agents": "Enabled LLM agents",
        "fallback_agents": "Fallback / rule modules",
        "not_configured": "Not configured; using local rule fallback",
        "yes": "Yes",
        "no": "No",
        "tom_settings": "ToM Player Reasoning Settings",
        "tom_settings_help": "WolfLens does not assume all players are equally rational. If unset, it uses a default mixed ToM profile; manual settings override player reasoning levels for strategy evaluation.",
        "focus_player": "Focus player",
        "situation_route": "Situation Routing",
        "mind_states": "Player Mind States",
        "tom_strategy_eval": "Candidate Strategy ToM Evaluation",
        "reasoning_level": "Reasoning level",
        "likely_beliefs": "Current beliefs / suspicions",
        "persuasion": "Persuasion",
        "exposure_risk": "Exposure risk",
        "misunderstanding_risk": "Misunderstanding risk",
        "safer_wording": "Safer wording",
    },
}


def t(language: Language, key: str) -> str:
    return TEXT.get(language, TEXT["zh"]).get(key, key)


def level_label(level: str, language: Language) -> str:
    zh = {"low": "低", "medium": "中", "high": "高"}
    en = {"low": "Low", "medium": "Medium", "high": "High"}
    return (zh if language == "zh" else en).get(level, level)


def mode_value(label: str) -> str:
    if "上帝" in label or "Omniscient" in label:
        return "omniscient_replay"
    return "player_view"


def input_format_value(label: str) -> str:
    if "YAML" in label:
        return "yaml"
    return "text"
