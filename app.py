from __future__ import annotations

from pathlib import Path
import re

import streamlit as st
import yaml

from wolflens.i18n import input_format_value, mode_value, t
from wolflens.llm_client import LLMClient
from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import KnownRole, Language, UserPerspective
from wolflens.ui_components import render_coach_overview, render_diagnostics, render_player_advice_selector, render_player_public_states


ROOT = Path(__file__).parent
SAMPLE_CN = ROOT / "examples" / "sample_game_6p_cn.txt"
SAMPLE_EN = ROOT / "examples" / "sample_game_6p_en.txt"
SAMPLE_YAML = ROOT / "examples" / "sample_game_6p.yaml"


def init_state() -> None:
    if "language" not in st.session_state:
        st.session_state.language = "zh"
    if "game_text" not in st.session_state:
        st.session_state.game_text = SAMPLE_CN.read_text(encoding="utf-8")


def set_example(language: Language) -> None:
    st.session_state.game_text = (SAMPLE_CN if language == "zh" else SAMPLE_EN).read_text(encoding="utf-8")


init_state()
st.set_page_config(page_title="WolfLens", page_icon="WL", layout="wide")

st.markdown(
    """
    <style>
    .block-container { max-width: 1120px; padding-top: 2rem; }
    div[data-testid="stTextArea"] textarea { border-radius: 12px; min-height: 270px; }
    div[data-testid="stMetric"] { background: #f7f8fa; border: 1px solid #eceef2; border-radius: 10px; padding: 12px; }
    .stButton > button { border-radius: 10px; font-weight: 650; }
    h1 { letter-spacing: 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

top_left, top_right = st.columns([1.6, 1])
with top_left:
    st.title("WolfLens")
with top_right:
    language_label = st.radio("语言" if st.session_state.language == "zh" else "Language", ["中文", "English"], horizontal=True)

language: Language = "zh" if language_label == "中文" else "en"
st.session_state.language = language
st.caption("WolfLens 是一个狼人杀复盘与下一步策略辅助工具。它不直接告诉你谁一定是狼，而是帮你看清主线、站边、票型和下一句该怎么说。" if language == "zh" else t(language, "page_subtitle"))

settings_cols = st.columns([1, 1, 1, 1])
with settings_cols[0]:
    mode_label = st.radio(t(language, "mode"), [t(language, "player_view"), t(language, "omniscient_replay")], index=0)
with settings_cols[1]:
    input_label = st.radio(t(language, "input_type"), [t(language, "natural_text"), t(language, "advanced")], index=0)
with settings_cols[2]:
    if st.button("加载中文示例" if language == "zh" else "Load Chinese sample", use_container_width=True):
        st.session_state.game_text = SAMPLE_CN.read_text(encoding="utf-8")
with settings_cols[3]:
    if st.button("Load English sample" if language == "en" else "加载英文示例", use_container_width=True):
        st.session_state.game_text = SAMPLE_EN.read_text(encoding="utf-8")

control_cols = st.columns([3, 1])
with control_cols[1]:
    if st.button(t(language, "clear"), use_container_width=True):
        st.session_state.game_text = ""

llm_status = LLMClient().status()
input_format = input_format_value(input_label)
if input_format == "yaml" and not st.session_state.game_text.lstrip().startswith(("config:", "{")):
    st.session_state.game_text = SAMPLE_YAML.read_text(encoding="utf-8")

text = st.text_area(
    t(language, "input_label"),
    key="game_text",
    placeholder=t(language, "placeholder"),
    height=300,
)

players_in_text = sorted(set(re.findall(r"\bP\d+\b", text, flags=re.I)), key=lambda p: int(p[1:])) if text else []
if not players_in_text:
    players_in_text = [f"P{i}" for i in range(1, 7)]

with st.expander("我的视角设置" if language == "zh" else "My Perspective", expanded=True):
    st.caption(
        "如果不知道就保持不确定。WolfLens 会把这些信息当作你的视角，不会把它伪装成公共事实。"
        if language == "zh"
        else "Leave fields unknown if unsure. WolfLens treats these as your perspective, not public facts."
    )
    p_cols = st.columns(3)
    with p_cols[0]:
        self_player = st.selectbox("我的玩家编号" if language == "zh" else "My player", ["不确定/公共视角"] + players_in_text)
    with p_cols[1]:
        camp_label = st.selectbox("我的阵营" if language == "zh" else "My camp", ["不确定/复盘公共视角", "好人阵营", "狼人阵营", "第三方/特殊阵营"])
    with p_cols[2]:
        role_label = st.selectbox("我的身份" if language == "zh" else "My role", ["不确定/不公开", "平民", "预言家", "女巫", "猎人", "守卫", "狼人", "狼王", "白狼王", "其他"])
    known_text = st.text_area(
        "已知队友 / 已知身份（可留空，每行：P2 狼人 确定）" if language == "zh" else "Known allies / roles (optional, one per line: P2 werewolf confirmed)",
        height=90,
        placeholder="P2 狼人 确定\nP5 金水 推测" if language == "zh" else "P2 werewolf confirmed\nP5 confirmed good inferred",
    )

with st.expander(t(language, "tom_settings"), expanded=False):
    st.caption(t(language, "tom_settings_help"))
    focus_player = st.selectbox(t(language, "focus_player"), players_in_text, index=0)
    tom_overrides: dict[str, int] = {}
    for idx in range(0, len(players_in_text), 4):
        cols = st.columns(min(4, len(players_in_text) - idx))
        for col, player in zip(cols, players_in_text[idx : idx + 4], strict=False):
            with col:
                tom_overrides[player] = st.selectbox(
                    f"{player} {t(language, 'reasoning_level')}",
                    [0, 1, 2, 3],
                    index=1,
                    key=f"tom-{player}",
                )

run = st.button("开始复盘" if language == "zh" else "Start Review", type="primary", use_container_width=True)

if not run:
    st.info("粘贴一段不完整对局文本，WolfLens 会先给一屏关键结论，再让你展开证据链。" if language == "zh" else "Paste a partial game log. WolfLens will show compact conclusions first, then let you drill into evidence.")
    st.stop()

pipeline = WolfLensPipeline()
try:
    text_for_run = text
    if input_format == "yaml":
        data = yaml.safe_load(text_for_run) or {}
        data.setdefault("config", {})
        data["config"]["mode"] = mode_value(mode_label)
        text_for_run = yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
    camp_map = {"好人阵营": "good", "狼人阵营": "werewolf", "第三方/特殊阵营": "third_party", "不确定/复盘公共视角": "public"}
    role_map = {
        "平民": "villager",
        "预言家": "seer",
        "女巫": "witch",
        "猎人": "hunter",
        "守卫": "guard",
        "狼人": "werewolf",
        "狼王": "wolf_king",
        "白狼王": "white_wolf_king",
        "其他": "other",
        "不确定/不公开": "unknown",
    }
    known_roles: list[KnownRole] = []
    for raw_line in known_text.splitlines():
        parts = raw_line.strip().split()
        if not parts:
            continue
        known_roles.append(
            KnownRole(
                player_id=parts[0],
                role=parts[1] if len(parts) > 1 else "unknown",
                certainty="confirmed" if any(token in raw_line for token in ["确定", "confirmed"]) else ("inferred" if any(token in raw_line for token in ["推测", "inferred"]) else "uncertain"),
                note=raw_line.strip(),
            )
        )
    user_perspective = UserPerspective(
        self_player_id=None if self_player.startswith("不确定") else self_player,
        self_camp=camp_map.get(camp_label, "public"),
        self_role=role_map.get(role_label, "unknown"),
        known_allies=known_roles if camp_map.get(camp_label) == "werewolf" else [],
        known_confirmed_good=[item.player_id for item in known_roles if item.role in {"金水", "明好", "confirmed_good"}],
        uncertainty_notes=[] if known_roles else ["用户未提供已知队友或已知身份。"],
    )
    result = pipeline.run(
        text_for_run,
        input_format=input_format,
        language=language,
        focus_player=focus_player,
        tom_level_overrides=tom_overrides,
        user_perspective=user_perspective,
    )
except Exception as exc:
    st.error(("分析失败：" if language == "zh" else "Analysis failed: ") + str(exc))
    st.stop()

compact = result.compact_report
detailed = result.detailed_report
if not compact or not detailed:
    st.error("报告生成失败。" if language == "zh" else "Report generation failed.")
    st.stop()

metric_cols = st.columns(4)
metric_cols[0].metric("玩家" if language == "zh" else "Players", len(result.config.players))
metric_cols[1].metric("存活" if language == "zh" else "Alive", len(result.state.alive_players))
metric_cols[2].metric("缺失信息" if language == "zh" else "Missing", len(result.missing_info.items) if result.missing_info else 0)
metric_cols[3].metric("解析置信度" if language == "zh" else "Parse confidence", f"{(result.parse_result.parse_confidence if result.parse_result else 0):.2f}")

render_coach_overview(result, language)
render_player_public_states(result, language)

advice_options = ["我自己"] + result.config.players
selected_advice_player = st.selectbox("我想看谁的下一步建议？" if language == "zh" else "Who do you want advice for?", advice_options)
render_player_advice_selector(result, selected_advice_player, language)

structured = {
    "config": result.config.model_dump(),
    "events": [event.model_dump() for event in result.events],
    "evidence_store": {key: card.model_dump() for key, card in result.evidence_store.items()},
    "missing_info": result.missing_info.model_dump() if result.missing_info else {},
    "assumptions": result.assumptions.model_dump() if result.assumptions else {},
    "routing_decision": result.routing_decision.model_dump() if result.routing_decision else {},
    "mind_states": {player: mind.model_dump() for player, mind in result.mind_states.items()},
    "candidate_strategies": [item.model_dump() for item in result.candidate_strategies],
    "tom_evaluations": [item.model_dump() for item in result.tom_evaluations],
    "user_perspective": result.user_perspective.model_dump() if result.user_perspective else {},
    "conflict_frame": result.conflict_frame.model_dump() if result.conflict_frame else {},
    "player_public_states": [item.model_dump() for item in result.player_public_states],
    "player_advices": {key: item.model_dump() for key, item in result.player_advices.items()},
    "llm_agent_usage": result.llm_agent_usage,
}
render_diagnostics(result, structured, language, llm_status=llm_status)
