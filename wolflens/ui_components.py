from __future__ import annotations

import streamlit as st

from .i18n import t


def bullet_list(items: list[str]) -> None:
    for item in items:
        st.markdown(f"- {item}")


def render_action_groups(groups: dict[str, list[str]]) -> None:
    cols = st.columns(len(groups) or 1)
    for col, (title, items) in zip(cols, groups.items(), strict=False):
        with col:
            st.markdown(f"**{title}**")
            bullet_list(items)


def render_evidence_chip(evidence_id: str, evidence_store: dict, lang: str) -> str:
    card = evidence_store.get(evidence_id)
    if not card:
        return f"{t(lang, 'unknown_evidence')} {evidence_id}"
    return card.short_label


def render_evidence_detail(evidence_card, lang: str) -> None:
    st.markdown(
        f"""
        <div style="border:1px solid #e5e7eb;border-radius:10px;padding:12px;background:#fafafa;margin:6px 0 10px 0;">
        <strong>{evidence_card.short_label}</strong><br/>
        <span style="color:#6b7280;font-size:0.88rem;">{t(lang, 'internal_id')}: {evidence_card.evidence_id} · {t(lang, 'source_event')}: {evidence_card.source_event_id}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    rows = [
        (t(lang, "original_text"), evidence_card.source_text),
        (t(lang, "interpretation"), evidence_card.interpretation),
        (t(lang, "affected_players"), ", ".join(evidence_card.affected_players) or "-"),
        (t(lang, "supports"), ", ".join(evidence_card.supports) or "-"),
        (t(lang, "weakens"), ", ".join(evidence_card.weakens) or "-"),
        (t(lang, "uncertainty"), evidence_card.uncertainty),
        (t(lang, "agent_source"), ", ".join(evidence_card.agent_source) if isinstance(evidence_card.agent_source, list) else str(evidence_card.agent_source)),
    ]
    for label, value in rows:
        st.markdown(f"**{label}**：{value}")


def render_evidence_list(evidence_ids: list[str], evidence_store: dict, lang: str, key_prefix: str, mode: str = "inline_cards") -> None:
    if not evidence_ids:
        st.caption("暂无可展开依据" if lang == "zh" else "No drilldown evidence yet")
        return
    for idx, evidence_id in enumerate(evidence_ids):
        card = evidence_store.get(evidence_id)
        label = render_evidence_chip(evidence_id, evidence_store, lang)
        badge = card.source_event_id if card else evidence_id
        if mode == "expander":
            with st.expander(f"{label} · {badge}", expanded=False):
                if card:
                    render_evidence_detail(card, lang)
                else:
                    st.warning(f"{t(lang, 'unknown_evidence')} {evidence_id}")
        else:
            if hasattr(st, "container"):
                try:
                    container = st.container(border=True)
                except TypeError:
                    container = st.container()
            else:
                container = st
            with container:
                st.markdown(f"**{label}** · `{badge}`")
                if card:
                    render_evidence_detail(card, lang)
                else:
                    st.warning(f"{t(lang, 'unknown_evidence')} {evidence_id}")


def render_compact_report(compact, evidence_store: dict | None = None) -> None:
    evidence_store = evidence_store or {}
    lang = compact.language
    st.subheader(compact.headline)

    st.markdown(f"#### {compact.section_titles.get('takeaways', 'Takeaways')}")
    bullet_list(compact.key_takeaways)
    if compact.confidence_note:
        st.caption(compact.confidence_note)

    st.markdown(f"#### {compact.section_titles.get('risk', 'Player risk')}")
    hidden_cols = {"evidence_ids"}
    visible_rows = [{k: v for k, v in row.items() if k not in hidden_cols} for row in compact.player_risk_cards]
    st.dataframe(visible_rows, use_container_width=True, hide_index=True)
    with st.expander(t(lang, "view_evidence"), expanded=False):
        for idx, row in enumerate(compact.player_risk_cards):
            player = row.get("玩家") or row.get("Player") or f"P{idx + 1}"
            st.markdown(f"**{player}**")
            render_evidence_list(row.get("evidence_ids", []), evidence_store, lang, f"risk-{idx}", mode="inline_cards")

    st.markdown(f"#### {compact.section_titles.get('evidence', 'Evidence')}")
    for idx, item in enumerate(compact.top_evidence):
        evidence_id = item.get("evidence_id")
        title = item.get("证据") or item.get("Evidence") or render_evidence_chip(evidence_id, evidence_store, lang)
        impact = item.get("影响") or item.get("Impact") or ""
        players = item.get("相关玩家") or item.get("Affected players") or ""
        verify = item.get("需要验证") or item.get("Need to verify") or ""
        st.markdown(f"**{idx + 1}. {title}**")
        st.caption(f"{impact} · {players}")
        if evidence_id:
            with st.expander(t(lang, "evidence_details"), expanded=False):
                card = evidence_store.get(evidence_id)
                if card:
                    render_evidence_detail(card, lang)
                else:
                    st.warning(f"{t(lang, 'unknown_evidence')} {evidence_id}")
                if verify:
                    st.markdown(f"**{t(lang, 'view_evidence')}**：{verify}")

    st.markdown(f"#### {compact.section_titles.get('actions', 'Next actions')}")
    render_action_groups(compact.next_actions)


def render_coach_overview(result, lang: str) -> None:
    if lang != "zh":
        render_compact_report(result.compact_report, result.evidence_store)
        return
    conflict = result.conflict_frame
    missing = result.missing_info.items if result.missing_info else []
    st.subheader("一眼复盘")
    if conflict:
        st.markdown(f"### 当前主线：{_conflict_title(conflict)}")
        if conflict.explanation:
            st.caption(conflict.explanation)
        cols = st.columns(4)
        groups = [
            (conflict.side_a_label or "一侧", conflict.side_a_players, "这组玩家在票型或发言上把压力打向这一线。"),
            (conflict.side_b_label or "另一侧", conflict.side_b_players, "这组玩家更靠近另一条票线或身份线。"),
            ("中立/摇摆", conflict.neutral_players, "暂时没有明确站死边，或信息量不够。"),
            ("待复查", conflict.review_priority_players, "不是定狼位，而是推动局势但理由还要补清楚。"),
        ]
        for col, (title, players, empty) in zip(cols, groups, strict=False):
            with col:
                try:
                    box = st.container(border=True)
                except TypeError:
                    box = st.container()
                with box:
                    st.markdown(f"**{title}**")
                    if players:
                        for player in players:
                            detail = _state_reason(result, player)
                            st.markdown(f"- **{player}**：{detail}")
                    else:
                        st.caption(empty)
    reliability, reason = _reliability_note(result, missing)
    st.markdown(f"**当前分析可靠性：{reliability}。** 原因：{reason}")


def render_player_public_states(result, lang: str) -> None:
    if lang != "zh":
        st.subheader("Player Table State")
    else:
        st.subheader("场上玩家状态")
    for idx in range(0, len(result.player_public_states), 3):
        cols = st.columns(min(3, len(result.player_public_states) - idx))
        for col, state in zip(cols, result.player_public_states[idx : idx + 3], strict=False):
            with col:
                try:
                    box = st.container(border=True)
                except TypeError:
                    box = st.container()
                with box:
                    status = {"alive": "存活", "eliminated": "出局", "unknown": "未知"}.get(state.alive_status, state.alive_status)
                    st.markdown(f"**{state.player_id}** · {status}")
                    st.caption(f"当前立场：{state.stance}")
                    st.write(f"动作：{'、'.join(state.action_tags) if state.action_tags else '信息不足'}")
                    st.write(state.attention_reason)
                    st.markdown(f"**建议追问**：{state.suggested_question}")
                    if state.evidence_ids:
                        with st.popover("查看依据" if lang == "zh" else "View evidence"):
                            render_evidence_list(state.evidence_ids, result.evidence_store, lang, f"public-{state.player_id}", mode="inline_cards")


def render_player_advice_selector(result, selected: str, lang: str) -> None:
    st.subheader("选择玩家查看建议" if lang == "zh" else "Choose a Player for Advice")
    advice = result.player_advices.get(selected)
    if not advice and selected != "我自己":
        advice = result.player_advices.get(selected.upper())
    if not advice:
        st.info("暂无这个玩家的建议。" if lang == "zh" else "No advice for this player yet.")
        return
    try:
        box = st.container(border=True)
    except TypeError:
        box = st.container()
    with box:
        st.markdown(f"### {selected}")
        st.markdown(f"**当前处境**：{advice.current_position}")
        st.markdown("**最该补的一句话**")
        st.info(advice.best_next_sentence)
        st.markdown("**最不该说的话**")
        st.warning(advice.avoid_sentence)
        st.markdown("**可选策略**")
        for idx, strategy in enumerate(advice.strategies[:3], start=1):
            st.markdown(f"**{idx}. {strategy.action}**")
            st.write(f"收益：{strategy.benefit}")
            st.write(f"风险：{strategy.risk}")
            if strategy.speech_template:
                st.caption(f"可参考话术：{strategy.speech_template}")
        if advice.tom_effects:
            st.markdown("**ToM 影响**")
            bullet_list(advice.tom_effects)


def render_diagnostics(result, structured: dict, language: str, llm_status: dict | None = None) -> None:
    labels = {
        "zh": {
            "title": "系统诊断信息",
            "agent": "Agent 状态",
            "route": "分析路径说明",
            "raw": "高级结构化数据",
            "missing": "缺失信息",
            "evidence": "证据链与分析详情",
            "counter": "反事实推演",
        },
        "en": {
            "title": "System Diagnostics",
            "agent": "Agent Status",
            "route": "Analysis Path",
            "raw": "Advanced Structured Data",
            "missing": "Missing Information",
            "evidence": "Evidence Details",
            "counter": "Counterfactuals",
        },
    }[language]
    st.subheader(labels["title"])
    with st.expander(labels["agent"], expanded=False):
        if llm_status:
            st.write(f"LLM：{'启用' if llm_status.get('available') else '未配置，使用本地 fallback'}")
            st.write(f"Model：{llm_status.get('model') or '-'}")
        st.write("LLM Agent：")
        st.json(result.llm_agent_usage, expanded=False)
    with st.expander(labels["route"], expanded=False):
        route = result.routing_decision
        if route:
            st.write(f"situation_type: {route.situation_type}")
            st.write(f"confidence: {route.confidence:.2f}")
            st.write(f"selected_analyzers: {', '.join(route.selected_analyzers)}")
            st.write(f"missing_info_flags: {', '.join(route.missing_info_flags)}")
            st.write(f"requires_tom: {route.requires_tom}")
            st.write(f"requires_counterfactual: {route.requires_counterfactual}")
        if result.critic_notes:
            st.markdown("**Critic notes**")
            bullet_list(result.critic_notes)
    with st.expander(labels["evidence"], expanded=False):
        if result.detailed_report:
            st.markdown("**完整时间线**" if language == "zh" else "**Full timeline**")
            bullet_list(result.detailed_report.full_timeline)
            st.dataframe(result.detailed_report.speech_signals, use_container_width=True, hide_index=True)
    with st.expander(labels["missing"], expanded=False):
        if result.detailed_report:
            bullet_list(result.detailed_report.missing_info)
            bullet_list(result.detailed_report.assumptions)
    with st.expander(labels["counter"], expanded=False):
        if result.detailed_report:
            bullet_list(result.detailed_report.counterfactuals)
    with st.expander(labels["raw"], expanded=False):
        st.json(structured, expanded=False)


def _conflict_title(conflict) -> str:
    if conflict.side_a_label and conflict.side_b_label:
        a = conflict.side_a_label.replace(" 线", "")
        b = conflict.side_b_label.replace(" 线", "")
        if conflict.conflict_type == "claim_conflict":
            return f"{a} vs {b} 身份对跳"
        return f"{a} vs {b} 票型冲突"
    return conflict.explanation or "主线未成型"


def _state_reason(result, player: str) -> str:
    for state in result.player_public_states:
        if state.player_id == player:
            return state.attention_reason
    return "信息不足，先看后续发言和票型。"


def _reliability_note(result, missing: list) -> tuple[str, str]:
    important = [item.message.rstrip("。") for item in missing if item.category in {"blocking", "important"}]
    if not important and result.parse_result and result.parse_result.parse_confidence >= 0.8:
        return "较高", "日志结构比较完整，且关键事件链较清楚。"
    if result.parse_result and result.parse_result.parse_confidence >= 0.55:
        reason = "能看到主线冲突和部分票型，但缺少" + "、".join(important[:3]) if important else "日志仍是概述文本，部分发言不是原文。"
        return "中等", reason
    return "偏低", "玩家、角色或事件链缺失较多，只能给复盘方向，不能给强结论。"


def render_detailed_sections(detailed, structured: dict, language: str) -> None:
    labels = {
        "zh": {
            "details": "证据链与分析详情",
            "missing": "缺失信息与分析假设",
            "counter": "反事实推演",
            "advanced": "高级结构化数据",
            "timeline": "完整时间线",
            "signals": "发言信号",
            "belief": "身份倾向依据",
        },
        "en": {
            "details": "Evidence Chain and Analysis Details",
            "missing": "Missing Information and Assumptions",
            "counter": "Counterfactual Exploration",
            "advanced": "Advanced Structured Data",
            "timeline": "Full timeline",
            "signals": "Speech signals",
            "belief": "Belief rationale",
        },
    }[language]

    with st.expander(labels["details"], expanded=False):
        st.markdown(f"**{labels['timeline']}**")
        bullet_list(detailed.full_timeline)
        st.markdown(f"**{labels['signals']}**")
        st.dataframe(detailed.speech_signals, use_container_width=True, hide_index=True)
        st.markdown(f"**{labels['belief']}**")
        st.dataframe(detailed.belief_analysis, use_container_width=True, hide_index=True)
        if detailed.evidence_cards:
            st.markdown("**Evidence Cards**" if language == "en" else "**证据卡**")
            rows = [card.model_dump() for card in detailed.evidence_cards]
            st.dataframe(rows, use_container_width=True, hide_index=True)

    with st.expander(labels["missing"], expanded=False):
        bullet_list(detailed.missing_info)
        st.markdown("**Assumptions**" if language == "en" else "**分析假设**")
        bullet_list(detailed.assumptions)

    with st.expander(labels["counter"], expanded=False):
        bullet_list(detailed.counterfactuals)

    with st.expander(labels["advanced"], expanded=False):
        st.json(structured, expanded=False)


def render_situation_and_tom(result, lang: str) -> None:
    labels = {
        "zh": {
            "route": "局面识别",
            "mind": "玩家心智画像",
            "strategy": "候选策略 ToM 评估",
            "analyzers": "调用分析器",
            "reason": "识别理由",
            "level": "思考层级",
            "beliefs": "当前倾向/怀疑对象",
            "intents": "可能意图",
            "persuasion": "说服力",
            "exposure": "暴露风险",
            "misunderstanding": "误解风险",
            "adjustment": "更稳表达",
        },
        "en": {
            "route": "Situation Routing",
            "mind": "Player Mind States",
            "strategy": "Candidate Strategy ToM Evaluation",
            "analyzers": "Selected analyzers",
            "reason": "Routing reason",
            "level": "Reasoning level",
            "beliefs": "Current beliefs / suspicions",
            "intents": "Likely intents",
            "persuasion": "Persuasion",
            "exposure": "Exposure risk",
            "misunderstanding": "Misunderstanding risk",
            "adjustment": "Safer wording",
        },
    }[lang]

    with st.expander(labels["route"], expanded=True):
        route = result.routing_decision
        if route:
            c1, c2, c3 = st.columns(3)
            c1.metric("Type" if lang == "en" else "类型", route.situation_type)
            c2.metric("Confidence" if lang == "en" else "置信度", f"{route.confidence:.2f}")
            c3.metric("ToM", "Yes" if route.requires_tom else "No")
            st.write(f"**{labels['analyzers']}**：{', '.join(route.selected_analyzers)}")
            st.write(f"**{labels['reason']}**：{route.reason}")

    with st.expander(labels["mind"], expanded=False):
        minds = list(result.mind_states.values())
        for idx in range(0, len(minds), 3):
            cols = st.columns(min(3, len(minds) - idx))
            for col, mind in zip(cols, minds[idx : idx + 3], strict=False):
                with col:
                    try:
                        box = st.container(border=True)
                    except TypeError:
                        box = st.container()
                    with box:
                        st.markdown(f"**{mind.player_id}**")
                        st.write(f"{labels['level']}: {mind.reasoning_level}")
                        beliefs = mind.current_beliefs[:3] or (["暂无"] if lang == "zh" else ["None yet"])
                        st.caption(f"{labels['beliefs']}: {'; '.join(beliefs)}")
                        intents = mind.likely_intents[:2] or (["暂无"] if lang == "zh" else ["None yet"])
                        st.caption(f"{labels['intents']}: {'; '.join(intents)}")

    with st.expander(labels["strategy"], expanded=False):
        for eval_item in result.tom_evaluations:
            try:
                box = st.container(border=True)
            except TypeError:
                box = st.container()
            with box:
                st.markdown(f"**{eval_item.candidate_action}**")
                c1, c2, c3 = st.columns(3)
                c1.metric(labels["persuasion"], f"{eval_item.persuasion_score:.2f}")
                c2.metric(labels["exposure"], f"{eval_item.exposure_risk:.2f}")
                c3.metric(labels["misunderstanding"], f"{eval_item.misunderstanding_risk:.2f}")
                st.write(eval_item.explanation)
                st.write(f"**{labels['adjustment']}**：{eval_item.recommended_adjustment}")
                st.caption(eval_item.vote_impact)
