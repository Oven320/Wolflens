from __future__ import annotations

import re
from io import StringIO
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
import yaml

from wolflens.llm_client import LLMClient
from wolflens.memory_store import (
    DuplicateMemoryError,
    delete_game_memory,
    list_player_profiles,
    list_saved_games,
    load_game_memory,
    save_current_game_memory,
)
from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import GameConfig, GameEvent, Language, UserPerspective
from wolflens.example_inputs import get_next_example_index, load_example_cursor, load_example_inputs, save_example_cursor
from wolflens.feedback_store import (
    delete_preference_rule,
    latest_revisions_for_game,
    list_preference_rules,
    make_feedback_record,
    save_feedback,
    save_feedback_with_optional_preference,
    set_preference_disabled,
    stable_game_id,
)
from wolflens.phase_normalizer import sort_phase_key
from wolflens.player_registry import get_authoritative_players
from wolflens.sft_review_adapter import generate_review_preview
from wolflens.ui_components import (
    inject_light_theme,
    render_brand_header,
    render_step_indicator,
    get_wolf_mascot_svg,
    svg_to_data_img,
    generate_werewolf_circle_svg,
    render_arrow_toggles,
    render_legend_row,
    render_left_info_panel,
    render_left_info_panel_phase,
    render_right_correction_panel,
    render_quick_fix_buttons,
    render_logic_chain_personal,
    render_logic_chain_faction,
    render_logic_chain_review,
    render_event_edit_form,
    render_event_table_editor,
    render_add_event_form,
    render_diagnostics,
    render_phase_tabs,
    _get_phase_events,
    get_correction_phase_events,
    _compute_alive_dead_for_phase,
    build_board_players,
    rename_player_references,
    render_player_edit_form,
    split_phase_events,
    render_speech_stream,
    render_vote_cards,
    render_relation_cards,
    render_public_phase_summary,
    get_board_player_count,
    get_board_label,
    get_board_default_roles,
    _frame_label,
    _all_players,
    _render_event_card_with_edit,
    get_csv_template,
    get_avatar_by_player,
)

ROOT = Path(__file__).parent
SAMPLE_CN = ROOT / "examples" / "sample_game_6p_cn.txt"
SAMPLE_EN = ROOT / "examples" / "sample_game_6p_en.txt"
SAMPLE_YAML = ROOT / "examples" / "sample_game_6p.yaml"


# ═════════════════════════════════════════════════════════════════════════════
# Session state
# ═════════════════════════════════════════════════════════════════════════════

def init_state() -> None:
    defaults = {
        "step": 1,
        "language": "zh",
        "game_text": "",
        "input_format": "text",
        "parse_data": None,
        "corrected_events": None,
        "corrected_config": None,
        "current_frame_idx": 0,
        "editing_event_id": None,
        "editing_player_name": None,
        "selected_player": None,
        "analysis_result": None,
        "user_perspective": None,
        "focus_player": None,
        "tom_overrides": {},
        "board_preset": "6",
        "board_preset_selector": "6",
        "board_role_config": "",
        "board_custom_player_count": 6,
        "win_condition": "kill_side",
        "has_sheriff": False,
        "view_perspective": "player",  # "player" or "reviewer"
        "show_add_form": False,
        "current_phase_idx": 0,
        "selected_element": None,
        "scroll_anchor": "correction-canvas",
        "app_view": "workflow",
        "selected_memory_game_id": None,
        "selected_memory_player_name": None,
        "memory_delete_confirm_game_id": None,
        "example_cursor": load_example_cursor(),
        "loaded_example_label": "",
        "loaded_example_source": "",
        "example_board_config": "",
        "example_players": [],
        "authoritative_players": [],
        "authoritative_player_count": 6,
        "sft_review_preview": None,
        "feedback_overrides": {},
        "feedback_trace": {
            "feedback_applied": [],
            "feedback_warnings": [],
            "user_modified_outputs": {},
        },
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if st.session_state.board_preset_selector not in {"6", "9", "12", "custom"}:
        _sync_board_settings()
    if not st.session_state.board_role_config:
        st.session_state.board_role_config = _format_role_config(get_board_default_roles("6"))


def reset_to_step(step: int) -> None:
    st.session_state.step = step
    if step <= 1:
        st.session_state.parse_data = None
        st.session_state.corrected_events = None
        st.session_state.corrected_config = None
        st.session_state.current_frame_idx = 0
        st.session_state.editing_event_id = None
        st.session_state.editing_player_name = None
        st.session_state.selected_player = None
        st.session_state.selected_element = None
        st.session_state.show_add_form = False
        st.session_state.authoritative_players = []
        st.session_state.authoritative_player_count = _selected_board_player_count()
        st.session_state.feedback_overrides = {}
        st.session_state.feedback_trace = {
            "feedback_applied": [],
            "feedback_warnings": [],
            "user_modified_outputs": {},
        }
    if step <= 2:
        st.session_state.analysis_result = None
        st.session_state.sft_review_preview = None


# ═════════════════════════════════════════════════════════════════════════════
# Helpers
# ═════════════════════════════════════════════════════════════════════════════

def _detect_input_format(text: str) -> str:
    t = text.strip()
    if t.startswith(("config:", "{")):
        return "yaml"
    if t.startswith("round,phase,actor"):
        return "csv"
    return "text"


def _parse_players_from_text(text: str) -> list[str]:
    if not text:
        return [f"P{i}" for i in range(1, 7)]
    players = sorted(
        set(re.findall(r"\bP\d+\b", text, flags=re.I)),
        key=lambda p: int(p[1:]),
    )
    return players or [f"P{i}" for i in range(1, 7)]


_ROLE_ALIASES = {
    "狼人": "werewolf",
    "狼": "werewolf",
    "werewolf": "werewolf",
    "预言家": "seer",
    "seer": "seer",
    "女巫": "witch",
    "witch": "witch",
    "猎人": "hunter",
    "hunter": "hunter",
    "守卫": "guard",
    "guard": "guard",
    "白狼王": "white_wolf_king",
    "普通狼人": "werewolf",
    "狼美人": "wolf_beauty",
    "骑士": "knight",
    "石像鬼": "gargoyle",
    "守墓人": "gravekeeper",
    "熊": "bear",
    "野孩子": "wild_child",
    "村民": "villager",
    "平民": "villager",
    "villager": "villager",
}


def _format_role_config(roles: dict[str, int]) -> str:
    labels = {
        "werewolf": "狼人",
        "seer": "预言家",
        "witch": "女巫",
        "hunter": "猎人",
        "guard": "守卫",
        "white_wolf_king": "白狼王",
        "wolf_beauty": "狼美人",
        "knight": "骑士",
        "gargoyle": "石像鬼",
        "gravekeeper": "守墓人",
        "bear": "熊",
        "wild_child": "野孩子",
        "villager": "村民",
    }
    return "\n".join(f"{labels.get(role, role)}: {count}" for role, count in roles.items())


def _parse_role_config(text: str) -> dict[str, int]:
    """Parse a small YAML or natural-language role map for UI board settings."""
    raw = text.strip()
    if not raw:
        return {}
    roles: dict[str, int] = {}
    try:
        loaded = yaml.safe_load(raw)
    except yaml.YAMLError:
        loaded = None
    if isinstance(loaded, dict):
        for key, value in loaded.items():
            role = _ROLE_ALIASES.get(str(key).strip().lower(), _ROLE_ALIASES.get(str(key).strip()))
            if role and isinstance(value, int) and value >= 0:
                roles[role] = value
    if roles:
        return roles
    role_pattern = (
        r"(?:(\d+)\s*)?"
        r"(普通狼人|白狼王|狼美人|石像鬼|守墓人|野孩子|狼人|预言家|女巫|猎人|守卫|骑士|熊|村民|平民|"
        r"werewolf|seer|witch|hunter|guard|villager)"
    )
    for count, label in re.findall(role_pattern, raw, flags=re.I):
        role = _ROLE_ALIASES.get(label.lower(), _ROLE_ALIASES.get(label))
        if role:
            roles[role] = roles.get(role, 0) + int(count or 1)
    return roles


def _is_standard_role_config_text(text: str) -> bool:
    return text in {
        _format_role_config(get_board_default_roles(key))
        for key in ("6", "9", "12")
    }


def _sync_board_settings() -> None:
    preset = st.session_state.get("board_preset_selector", "6")
    legacy_presets = {
        "标准版 · 6人局": "6",
        "标准版 · 9人局": "9",
        "标准版 · 12人局": "12",
    }
    preset = legacy_presets.get(preset, preset)
    st.session_state.board_preset_selector = preset
    st.session_state.board_preset = preset
    if preset != "custom":
        roles = get_board_default_roles(preset)
        st.session_state.board_role_config = _format_role_config(roles)
        st.session_state.board_custom_player_count = get_board_player_count(preset)
    else:
        if _is_standard_role_config_text(st.session_state.get("board_role_config", "")):
            st.session_state.board_role_config = ""


def _selected_board_roles() -> dict[str, int]:
    preset = st.session_state.get("board_preset", "6")
    if preset == "custom":
        return _parse_role_config(st.session_state.get("board_role_config", ""))
    return get_board_default_roles(preset)


def _selected_board_player_count() -> int:
    preset = st.session_state.get("board_preset", "6")
    if preset != "custom":
        return get_board_player_count(preset)
    return int(st.session_state.get("board_custom_player_count", 6))


def _apply_dataset_example(example: dict, index: int, total: int, source: str) -> None:
    players = [str(player) for player in example.get("players", [])]
    count = len(players) or len(_parse_players_from_text(str(example.get("game_text", ""))))
    board_config = str(example.get("board_config", ""))
    if count in {6, 9, 12} and f"{count}人标准" in board_config:
        preset = str(count)
        roles_text = _format_role_config(get_board_default_roles(preset))
    else:
        preset = "custom"
        roles_text = board_config
    st.session_state.game_text = str(example.get("game_text", ""))
    st.session_state.input_format = "text"
    st.session_state.board_preset_selector = preset
    st.session_state.board_preset = preset
    st.session_state.board_custom_player_count = count or 6
    st.session_state.board_role_config = roles_text
    st.session_state.win_condition = str(example.get("win_condition", "kill_side"))
    st.session_state.has_sheriff = bool(example.get("has_sheriff", False))
    st.session_state.selected_player = str(example.get("selected_player", "")) or None
    st.session_state.focus_player = st.session_state.selected_player
    st.session_state.example_board_config = board_config
    st.session_state.example_players = players
    st.session_state.authoritative_players = players or [f"P{i}" for i in range(1, count + 1)]
    st.session_state.authoritative_player_count = count or 6
    st.session_state.loaded_example_source = source
    st.session_state.loaded_example_label = (
        f"样例 {index + 1} / {total} · {board_config or '板子未标注'}"
    )
    st.session_state.parse_data = None
    st.session_state.corrected_events = None
    st.session_state.corrected_config = None
    st.session_state.analysis_result = None


def _load_next_dataset_example() -> None:
    examples, source = load_example_inputs()
    if not examples:
        st.session_state.game_text = SAMPLE_CN.read_text(encoding="utf-8")
        st.session_state.input_format = "text"
        st.session_state.loaded_example_label = "内置样例 · data/examples 暂不可用"
        st.session_state.loaded_example_source = str(SAMPLE_CN)
        return
    index, next_index = get_next_example_index(len(examples), st.session_state.get("example_cursor"))
    _apply_dataset_example(examples[index], index, len(examples), source)
    st.session_state.example_cursor = next_index
    save_example_cursor(next_index)


def _phase_identity(phase: dict) -> tuple[int, str]:
    return int(phase.get("round", 0) or 0), str(phase.get("phase", ""))


def build_full_timeline_phases(
    game_text: str,
    events: list[GameEvent],
    previous: list[dict] | None = None,
) -> list[dict]:
    """Return the stable correction-page phase source of truth.

    The correction canvas may filter visible events by phase, but the phase
    navigation itself should not be rebuilt from that filtered slice. Existing
    phases are preserved and newly introduced phases are appended in timeline
    order, so clicking a phase cannot shrink the tab list.
    """
    pipeline = WolfLensPipeline()
    text_phases = pipeline.parser.detect_text_phases(game_text)
    event_phases = pipeline.parser.detect_phases_from_events(events)
    detected = pipeline.parser.merge_phases(text_phases, event_phases)

    merged: dict[tuple[int, str], dict] = {}
    for phase in previous or []:
        merged[_phase_identity(phase)] = dict(phase)
    for phase in detected:
        key = _phase_identity(phase)
        if key in merged:
            merged[key].update({k: v for k, v in phase.items() if k != "event_count"})
        else:
            merged[key] = dict(phase)
    return sorted(merged.values(), key=sort_phase_key)


def get_full_timeline_phases(parse_data: dict, game_text: str, events: list[GameEvent]) -> list[dict]:
    phases = build_full_timeline_phases(
        game_text,
        events,
        previous=parse_data.get("full_timeline_phases") or [],
    )
    parse_data["full_timeline_phases"] = phases
    return [dict(phase) for phase in phases]


def _rebuild_frames() -> None:
    """Rebuild timeline frames from corrected events after user edits."""
    events = st.session_state.corrected_events
    corrected_config = st.session_state.get("corrected_config")
    players_list, _ = build_board_players(
        events,
        st.session_state.get("board_preset", "6"),
        configured_players=corrected_config.players if corrected_config else None,
        player_count=_selected_board_player_count(),
    )
    pipeline = WolfLensPipeline()
    st.session_state.parse_data["timeline_frames"] = pipeline.parser.build_timeline_frames(events, players_list)
    st.session_state.parse_data["full_timeline_phases"] = build_full_timeline_phases(
        st.session_state.get("game_text", ""),
        events,
        previous=st.session_state.parse_data.get("full_timeline_phases") or [],
    )
    st.session_state.analysis_result = None


def _next_event_id(events: list[GameEvent]) -> str:
    used = {event.event_id for event in events}
    index = len(events) + 1
    while f"E{index}" in used:
        index += 1
    return f"E{index}"


def _apply_player_status_correction(player_name: str, status: str, phase: dict) -> None:
    """Apply an explicit UI status correction without rewriting evidence text."""
    events = st.session_state.corrected_events
    normalized = {"alive": "存活", "eliminated": "出局", "unknown": "未知"}.get(status, status)
    public_deaths = [
        event for event in events
        if event.phase == "death" and event.public and (event.target or event.actor) == player_name
    ]
    if normalized == "出局" and not public_deaths:
        events.append(
            GameEvent(
                event_id=_next_event_id(events),
                round_id=int(phase.get("round", 0)),
                phase="death",
                target=player_name,
                content=f"{player_name} 出局",
                public=True,
                metadata={
                    "source_text": "用户在可视化修正页标记为出局",
                    "ui_correction": True,
                },
            )
        )
    elif normalized in {"存活", "未知"}:
        for event in public_deaths:
            event.public = False
            event.metadata = {
                **event.metadata,
                "ui_correction": True,
                "visibility_note": "用户在可视化修正页取消公开出局状态",
            }


# ═════════════════════════════════════════════════════════════════════════════
# Main
# ═════════════════════════════════════════════════════════════════════════════

def main() -> None:
    init_state()
    lang: Language = st.session_state.language

    st.set_page_config(page_title="WolfLens", page_icon="🐺", layout="wide")
    inject_light_theme()

    st.markdown(
        """
        <style>
        html,
        body,
        #root {
            overflow-y: auto !important;
            overflow-x: hidden !important;
            height: auto !important;
            min-height: 100vh !important;
        }
        .stApp,
        [data-testid="stAppViewContainer"] {
            overflow-y: auto !important;
            overflow-x: hidden !important;
            height: auto !important;
            min-height: 100vh !important;
        }
        .block-container {
            width: 96vw;
            max-width: 1680px;
            padding-top: 2.45rem;
            padding-left: 1.5rem;
            padding-right: 1.5rem;
            overflow: visible;
        }
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        [data-testid="stVerticalBlock"] {
            overflow: visible !important;
            height: auto !important;
            min-height: 0 !important;
        }
        div[data-testid="stHorizontalBlock"],
        div[data-testid="column"] {
            overflow: visible;
        }
        section[data-testid="stSidebar"] { display: none; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Header
    top_left, top_right = st.columns([2.2, 1])
    with top_left:
        render_brand_header(lang)
    with top_right:
        nav_a, nav_b = st.columns(2)
        with nav_a:
            memory_open = st.session_state.app_view == "memory"
            if st.button(
                "返回复盘" if memory_open and lang == "zh" else (
                    "Back" if memory_open else ("记忆库" if lang == "zh" else "Memory")
                ),
                key="memory_nav_toggle",
                use_container_width=True,
            ):
                st.session_state.app_view = "workflow" if memory_open else "memory"
                st.rerun()
        with nav_b:
            if st.button("EN" if lang == "zh" else "中文", key="lang_toggle", use_container_width=True):
                st.session_state.language = "en" if lang == "zh" else "zh"
                st.rerun()

    if st.session_state.app_view == "memory":
        _render_memory_library(lang)
        return

    render_step_indicator(st.session_state.step, lang)

    step = st.session_state.step
    if step == 1:
        _render_step_input(lang)
    elif step == 2:
        _render_step_correction(lang)
    elif step == 3:
        _render_step_output(lang)


# ═════════════════════════════════════════════════════════════════════════════
# Memory Library: explicit local summaries only
# ═════════════════════════════════════════════════════════════════════════════

def _render_memory_library(lang: Language) -> None:
    zh = lang == "zh"
    try:
        games = list_saved_games()
        player_memories = list_player_profiles()
        preference_rules = list_preference_rules()
    except ValueError as exc:
        st.error(("本地记忆文件暂时无法读取：" if zh else "Local memory store could not be read: ") + str(exc))
        return

    st.markdown(
        f"""<div class="wl-card-soft" style="margin:8px 0 18px;">
        <div style="font-size:1.34rem;font-weight:900;color:#24345f;">{"记忆库" if zh else "Memory Library"}</div>
        <div style="margin-top:6px;color:#7b87a7;font-size:.88rem;line-height:1.7;">
        {"这里只记录你主动保存到本地的复盘。玩家画像只总结历史游戏风格，不代表现实人格，也不会直接影响本局身份判断。"
        if zh else
        "This page only records replays you explicitly save locally. Player profiles summarize historical in-game style only; they do not describe real-world personality or affect current role reads."}
        </div>
        </div>""",
        unsafe_allow_html=True,
    )

    if not games and not player_memories and not preference_rules:
        _render_memory_empty_state(lang)
        return

    game_col, player_col, detail_col = st.columns([1, 1, 1.65])
    with game_col:
        st.markdown("### 历史对局" if zh else "### Saved Games")
        if not games:
            st.caption("暂无已保存对局。" if zh else "No saved games yet.")
        for game in games:
            game_id = str(game.get("game_id", ""))
            summary = str(game.get("one_line_summary") or game.get("title") or "").strip()
            label = summary[:20] + ("..." if len(summary) > 20 else "")
            if not label:
                label = game_id
            if st.button(
                label,
                key=f"memory-game-{game_id}",
                help=game_id,
                use_container_width=True,
                type="primary" if st.session_state.selected_memory_game_id == game_id else "secondary",
            ):
                st.session_state.selected_memory_game_id = game_id
                st.session_state.selected_memory_player_name = None
                st.rerun()

    with player_col:
        st.markdown("### 玩家名字" if zh else "### Players")
        if not player_memories:
            st.caption("暂无跨局游戏风格 / 策略画像。" if zh else "No cross-game style profiles yet.")
        for memory in player_memories:
            player_name = str(memory.get("player_name", ""))
            appearances = int(memory.get("appearance_count") or memory.get("appearances") or 0)
            if st.button(
                f"{player_name} · {appearances} 局" if zh else f"{player_name} · {appearances}",
                key=f"memory-player-{player_name}",
                use_container_width=True,
                type="primary" if st.session_state.selected_memory_player_name == player_name else "secondary",
            ):
                st.session_state.selected_memory_player_name = player_name
                st.session_state.selected_memory_game_id = None
                st.rerun()

    with detail_col:
        selected_player = st.session_state.selected_memory_player_name
        selected_game_id = st.session_state.selected_memory_game_id
        if selected_player:
            memory = next((item for item in player_memories if item.get("player_name") == selected_player), None)
            _render_player_memory_detail(memory, lang)
        elif selected_game_id:
            game = load_game_memory(selected_game_id)
            _render_game_memory_detail(game, lang)
        else:
            st.markdown("### 查看详情" if zh else "### Details")
            st.info("从左侧选择一局或一名玩家。" if zh else "Choose a saved game or player from the left.")
    _render_preference_memory_panel(preference_rules, lang)


def _render_preference_memory_panel(rules: list[dict], lang: Language) -> None:
    zh = lang == "zh"
    with st.expander("表达偏好 / ERPM" if zh else "Expression preferences / ERPM", expanded=False):
        st.caption(
            "这里只保存你主动勾选“记住”的建议改写，用来影响后续表达方式，不改变事实、证据和身份判断。"
            if zh
            else "Only opt-in advice edits are saved here. They affect wording, not facts or evidence."
        )
        if not rules:
            st.info("暂无反馈偏好。" if zh else "No preference rules yet.")
            return
        for rule in rules:
            pref_id = str(rule.get("card_id") or rule.get("preference_id", ""))
            disabled = bool(rule.get("disabled"))
            with st.container(border=True):
                status = "已禁用" if disabled and zh else ("Disabled" if disabled else ("启用中" if zh else "Enabled"))
                st.markdown(f"**{pref_id} · {rule.get('scope', '-')} / {rule.get('focus_type', '-')}**")
                st.caption(("状态：" if zh else "Status: ") + status)
                pr = rule.get("preference_rule") or {}
                st.caption(("偏好：" if zh else "Prefer: ") + "；".join((pr.get("prefer") or rule.get("prefer_patterns", []))[:3]))
                st.caption(("避免：" if zh else "Avoid: ") + "；".join((pr.get("avoid") or rule.get("avoid_patterns", []))[:3]))
                st.caption(("来源反馈：" if zh else "Source feedback: ") + "、".join(rule.get("source_feedback_ids", [])[:3]))
                st.caption(
                    ("强度/使用/成功/失败：" if zh else "Strength/use/success/failure: ")
                    + f"{rule.get('strength', 1)} / {rule.get('use_count', 0)} / {rule.get('success_count', 0)} / {rule.get('failure_count', 0)}"
                )
                if rule.get("edit_delta"):
                    st.caption(("改写变化：" if zh else "Edit delta: ") + str(rule["edit_delta"].get("tone_change", "")))
                c1, c2 = st.columns(2)
                with c1:
                    if st.button(("启用" if disabled else "禁用") if zh else ("Enable" if disabled else "Disable"), key=f"toggle-pref-{pref_id}"):
                        set_preference_disabled(pref_id, not disabled)
                        st.rerun()
                with c2:
                    if st.button("删除" if zh else "Delete", key=f"delete-pref-{pref_id}"):
                        delete_preference_rule(pref_id)
                        st.success("已删除偏好。" if zh else "Preference deleted.")
                        st.rerun()


def _render_memory_empty_state(lang: Language) -> None:
    zh = lang == "zh"
    st.markdown(
        f"""<div class="wl-card-soft" style="padding:34px;text-align:center;">
        <div style="font-size:2rem;margin-bottom:8px;">📚</div>
        <div style="font-size:1.12rem;font-weight:850;color:#24345f;">
        {"记忆库还是空的" if zh else "Your memory library is empty"}
        </div>
        <div style="margin-top:8px;color:#7b87a7;font-size:.88rem;line-height:1.7;">
        {"保存一次复盘后，这里会出现历史对局和玩家特点总结。"
        if zh else
        "After you save one replay, saved games and player summaries will appear here."}
        </div>
        </div>""",
        unsafe_allow_html=True,
    )


def _render_game_memory_detail(game: dict | None, lang: Language) -> None:
    zh = lang == "zh"
    if not game:
        st.info("未找到该局记录。" if zh else "Saved game not found.")
        return

    st.markdown("### 对局摘要" if zh else "### Game Summary")
    st.markdown(f"**{game.get('title') or game.get('game_id', '')}**")
    st.caption(("对局编号：" if zh else "Game ID: ") + str(game.get("game_id", "")))
    st.caption(("保存时间：" if zh else "Saved at: ") + str(game.get("saved_at") or game.get("created_at") or ""))

    meta_cols = st.columns(4)
    with meta_cols[0]:
        st.metric("玩家数" if zh else "Players", int(game.get("player_count") or len(game.get("players", []))))
    with meta_cols[1]:
        win_condition = game.get("win_condition", "unknown")
        st.metric("胜利规则" if zh else "Win rule", {"kill_side": "屠边", "kill_all": "屠城"}.get(win_condition, "未知"))
    with meta_cols[2]:
        st.metric("警长" if zh else "Sheriff", "有" if game.get("has_sheriff") else "无")
    with meta_cols[3]:
        st.metric("最终胜方" if zh else "Winner", str(game.get("final_winner") or "unknown"))

    st.caption(("板子：" if zh else "Board: ") + str(game.get("board_config") or "-"))
    st.caption("历史画像只用于复盘风格参考，不直接参与本局身份判断。" if zh else "Historical profiles are replay references only; they do not affect current role reads.")

    st.markdown("#### 玩家" if zh else "#### Players")
    names = [str(player.get("player_name", "")) for player in game.get("players", []) if player.get("player_name")]
    st.write("、".join(names) if zh else ", ".join(names))

    st.markdown("#### 一句话主线摘要" if zh else "#### Main Thread")
    st.write(game.get("one_line_summary") or ("暂无摘要。" if zh else "No summary saved."))

    delete_key = str(game.get("game_id", ""))
    st.markdown("#### 删除对局" if zh else "#### Delete Game")
    confirm = st.checkbox(
        "我确认删除这局，并重新计算相关玩家画像。" if zh else "I confirm deleting this game and rebuilding related player profiles.",
        key=f"confirm-delete-{delete_key}",
    )
    if st.button("删除对局" if zh else "Delete game", key=f"delete-game-{delete_key}", disabled=not confirm):
        try:
            delete_game_memory(delete_key)
            st.session_state.selected_memory_game_id = None
            st.session_state.selected_memory_player_name = None
            st.success("已删除该局，并重新计算玩家画像。" if zh else "Deleted this game and rebuilt player profiles.")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    with st.expander("展开阶段摘要" if zh else "Expand phase summaries", expanded=False):
        phases = game.get("phase_summary") or game.get("phases", [])
        shown: set[str] = set()
        count = 0
        for phase in phases:
            phase_id = str(phase.get("phase_id") or phase.get("label") or "-")
            summary = str(phase.get("summary", "")).strip()
            line = f"{phase_id}：{summary}" if summary else phase_id
            if line in shown:
                continue
            shown.add(line)
            st.caption("· " + line)
            count += 1
            if count >= 6:
                break
        if not shown:
            st.caption("暂无阶段摘要。" if zh else "No phase summaries saved.")

    with st.expander("调试信息 / 证据来源" if zh else "Debug / evidence sources", expanded=False):
        claims = game.get("key_claims", [])
        evidence_cards = []
        final_report = game.get("final_report", {})
        if isinstance(final_report, dict):
            compact = final_report.get("compact_report") or {}
            if isinstance(compact, dict):
                evidence_cards = compact.get("top_evidence") or []
        if not claims and not evidence_cards:
            st.caption("暂无已保存的关键判断。" if zh else "No saved key claims.")
        for claim in claims[:3]:
            st.caption("· " + str(claim.get("claim", "")))
        for evidence in evidence_cards[:3]:
            st.caption("· " + str(evidence.get("fact") or evidence.get("short_label") or ""))


def _render_player_memory_detail(memory: dict | None, lang: Language) -> None:
    zh = lang == "zh"
    if not memory:
        st.info("未找到该玩家画像。" if zh else "Player profile not found.")
        return

    player_name = str(memory.get("player_name", ""))
    appearances = int(memory.get("appearance_count") or memory.get("appearances", 0) or 0)
    st.markdown(f"### {player_name} 的游戏风格 / 策略画像" if zh else f"### {player_name}: In-game Style Profile")
    st.caption(
        "这是基于已记录狼人杀对局的游戏风格总结，不代表现实人格，也不用于直接判断身份。"
        if zh else
        "This summarizes observed in-game behavior from saved replays. It does not describe real-world personality or directly determine roles."
    )
    st.write(("已记录对局：" if zh else "Saved games: ") + str(appearances))

    if appearances < 3:
        st.info("样本较少，画像只作参考。" if zh else "Small sample; use this profile as a reference only.")

    summary = str(memory.get("style_summary", "")).strip()
    st.markdown("#### 特点总结" if zh else "#### Summary")
    st.write(summary or ("暂无可展示的跨局摘要。" if zh else "No cross-game summary available yet."))

    st.markdown("#### 常见倾向" if zh else "#### Common Tendencies")
    tags = (
        list(memory.get("common_actions", []))
        + list(memory.get("speech_style", []))
        + list(memory.get("voting_style", []))
        + list(memory.get("common_risks", []))
    )
    _render_memory_tags(tags[:6], lang)
    advice = str(memory.get("recommended_advice", "")).strip()
    if advice:
        st.markdown("#### 可改进建议" if zh else "#### Suggestions")
        st.write(advice)

    with st.expander("查看依据" if zh else "View basis", expanded=False):
        reps = memory.get("representative_evidence", [])[:3]
        if not reps:
            st.caption("暂无可展示的代表性依据。" if zh else "No representative basis yet.")
        for item in reps:
            text = str(item.get("text") or "").strip()
            game_id = str(item.get("game_id") or "")
            st.caption(f"· {game_id}：{text}" if game_id else "· " + text)

    st.markdown("#### 来源对局" if zh else "#### Source Games")
    st.caption("、".join(memory.get("game_ids", [])) if zh else ", ".join(memory.get("game_ids", [])))


def _render_memory_tags(tags: list[str], lang: Language) -> None:
    zh = lang == "zh"
    cleaned: list[str] = []
    for tag in tags:
        text = str(tag).strip()
        if text and text not in cleaned:
            cleaned.append(text)
    if not cleaned:
        st.caption("暂无稳定倾向。" if zh else "No stable tendencies yet.")
        return
    html = " ".join(
        f'<span style="display:inline-block;margin:0 6px 6px 0;padding:5px 10px;border-radius:999px;background:#f1f3ff;color:#44507a;font-size:.82rem;">{tag}</span>'
        for tag in cleaned
    )
    st.markdown(html, unsafe_allow_html=True)


def _render_memory_evidence_ref(ref: dict, lang: Language) -> None:
    zh = lang == "zh"
    evidence_ids = [str(item) for item in ref.get("evidence_ids", [])]
    scope = ref.get("visibility_scope", "visible_events")
    scope_label = (
        "仅使用当时可见信息" if scope == "visible_events" else "事后完整复盘信息"
    ) if zh else (
        "Visible information at the time" if scope == "visible_events" else "Full hindsight replay information"
    )
    phase = str(ref.get("visible_through_phase") or "-")
    game_id = str(ref.get("game_id") or "-")
    st.caption(
        f"{'来源对局' if zh else 'Game'}：{game_id} · "
        f"{'证据' if zh else 'Evidence'}：{', '.join(evidence_ids) or '-'} · "
        f"{scope_label} · {'可见至' if zh else 'Visible through'}：{phase}"
    )


# ═════════════════════════════════════════════════════════════════════════════
# Step 1: Input
# ═════════════════════════════════════════════════════════════════════════════

def _render_step_input(lang: Language) -> None:
    zh = lang == "zh"

    st.caption("先导入聊天记录，下一步会用流程图帮你检查解析是否正确。" if zh else "Import a game log first. The next step lets you verify the parsed flow visually.")

    # Main content: left (upload + text) and right (ready check)
    left, right = st.columns([2.5, 1])

    with left:
        st.markdown(
            f"""
            <div class="wl-upload-card" style="margin-bottom:10px;">
              <div style="display:flex;align-items:center;gap:24px;">
                <div style="width:128px;flex:0 0 auto;">{get_wolf_mascot_svg(118)}</div>
                <div>
                  <div style="font-size:1.38rem;font-weight:900;color:#21315f;">{"拖拽聊天记录到这里" if zh else "Drop chat logs here"}</div>
                  <div style="margin-top:8px;color:#7180a6;font-weight:650;">{"也可直接粘贴文本开始" if zh else "Or paste text directly below"}</div>
                  <div style="margin-top:10px;color:#8a96b8;font-size:.86rem;">{"支持文本、CSV、JSON、YAML" if zh else "Text, CSV, JSON, and YAML are supported"}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Action buttons row ──
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("📋 粘贴文本" if zh else "📋 Paste Text", use_container_width=True, key="btn_paste_mode"):
                pass  # just scrolls to text area
        with c2:
            st.button("☁️ 上传文件", use_container_width=True, key="btn_upload_hint")
        with c3:
            if st.button("📦 换一个输入样例" if zh else "📦 Next sample", use_container_width=True, key="btn_sample"):
                _load_next_dataset_example()
                st.rerun()

        with st.expander("上传文件（可选）", expanded=False):
            st.caption("主流程推荐直接粘贴文本；如需上传，可在这里选择 txt / csv / json / yaml 文件。")
            uploaded = st.file_uploader(
                "选择文件",
                type=["txt", "csv", "json", "yaml", "yml"],
                key="file_uploader_input",
                label_visibility="collapsed",
            )
            if uploaded is not None:
                content = StringIO(uploaded.getvalue().decode("utf-8")).read()
                st.session_state.game_text = content
                ext = Path(uploaded.name).suffix
                if ext == ".csv":
                    st.session_state.input_format = "csv"
                elif ext in (".yaml", ".yml", ".json"):
                    st.session_state.input_format = "yaml"
                else:
                    st.session_state.input_format = "text"
                st.rerun()

        # ── Text area ──
        text = st.text_area(
            "对局记录" if zh else "Game Log",
            key="game_text",
            placeholder=(
                "粘贴狼人杀对局记录...\n例如：6人局，2狼1预言家1女巫2村民。\nP1跳预言家说查验P2是好人..."
                if zh
                else "Paste Werewolf game log..."
            ),
            height=200,
            label_visibility="collapsed",
        )
        if st.session_state.get("loaded_example_label"):
            st.caption(st.session_state.loaded_example_label)

        st.markdown(f"### {'板子设置' if zh else 'Board Config'}")
        preset_labels = {
            "6": "标准版 · 6人局" if zh else "Standard · 6 players",
            "9": "标准版 · 9人局" if zh else "Standard · 9 players",
            "12": "标准版 · 12人局" if zh else "Standard · 12 players",
            "custom": "自定义" if zh else "Custom",
        }
        st.selectbox(
            "选择板子" if zh else "Choose board",
            list(preset_labels),
            format_func=lambda key: preset_labels[key],
            key="board_preset_selector",
            on_change=_sync_board_settings,
        )
        st.session_state.board_preset = st.session_state.board_preset_selector
        custom_board = st.session_state.board_preset == "custom"
        if custom_board and _is_standard_role_config_text(st.session_state.get("board_role_config", "")):
            st.session_state.board_role_config = ""
        if custom_board:
            st.number_input(
                "玩家数量" if zh else "Player count",
                min_value=1,
                max_value=30,
                step=1,
                key="board_custom_player_count",
            )
        roles_text = st.text_area(
            "自定义角色配置" if zh else "Role configuration",
            key="board_role_config",
            height=130,
            disabled=not custom_board,
            help=(
                "标准板子会自动填入角色配置。选择“自定义”后才可编辑。"
                if zh else
                "Standard presets fill role counts automatically. Choose Custom to edit."
            ),
        )
        parsed_roles = _parse_role_config(roles_text)
        role_count = sum(parsed_roles.values())
        board_count = _selected_board_player_count()
        if custom_board and not role_count:
            role_status = "角色配置待识别/未完整识别" if zh else "role config not fully recognized"
        else:
            role_status = str(role_count)
        st.caption(
            f"当前板子人数：{board_count}。角色配置合计：{role_status}。"
            if zh else
            f"Board players: {board_count}. Roles configured: {role_status}."
        )
        st.markdown(f"### {'前置规则' if zh else 'Game Rules'}")
        rule_left, rule_right = st.columns(2)
        with rule_left:
            st.radio(
                "胜利规则" if zh else "Win condition",
                ["kill_side", "kill_all"],
                format_func=lambda value: {"kill_side": "屠边", "kill_all": "屠城"}[value],
                horizontal=True,
                key="win_condition",
            )
        with rule_right:
            st.radio(
                "警长环节" if zh else "Sheriff phase",
                [True, False],
                format_func=lambda value: ("有警长" if value else "无警长") if zh else ("Sheriff" if value else "No sheriff"),
                horizontal=True,
                key="has_sheriff",
            )

        # ── Parse preview ──
        if st.session_state.game_text.strip():
            _show_parse_preview(st.session_state.game_text, lang)

    with right:
        # ── Ready check sidebar ──
        _render_ready_check(lang)

    # ── Bottom action buttons ──
    st.divider()
    bc = st.columns([1, 1, 3])
    with bc[0]:
        if st.button("开始解析", type="primary", use_container_width=True, key="btn_start_parse"):
            if not st.session_state.game_text.strip():
                st.warning("请先粘贴对局记录。" if zh else "Paste a game log first.")
                st.stop()
            st.session_state.input_format = _detect_input_format(st.session_state.game_text)
            st.session_state.step = 2
            st.rerun()
    with bc[1]:
        if st.button("下一条样例" if zh else "Next sample", use_container_width=True, key="btn_use_sample"):
            _load_next_dataset_example()
            st.rerun()


def _show_parse_preview(text: str, lang: Language) -> None:
    """Show a quick preview of parsed speech snippets."""
    zh = lang == "zh"
    st.markdown(f"### {'解析预览' if zh else 'Parse Preview'}")

    # Quick regex to find player speech patterns
    lines = text.strip().split("\n")[:8]
    preview_items = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Try to find P# patterns
        match = re.search(r'(P\d+).*?[:：](.+)', line)
        if match:
            preview_items.append(f"{match.group(1)}: {match.group(2)[:50]}")
        elif len(line) > 10:
            preview_items.append(line[:60] + ("..." if len(line) > 60 else ""))

    if preview_items:
        with st.container(border=True):
            for item in preview_items[:4]:
                st.caption(f"· {item}")
    else:
        st.caption("请输入对局记录以预览解析结果。" if zh else "Enter a game log to preview parse results.")


def _render_ready_check(lang: Language) -> None:
    """Render the ready check sidebar card."""
    zh = lang == "zh"
    has_text = bool(st.session_state.game_text.strip())
    players = _parse_players_from_text(st.session_state.game_text) if has_text else []
    has_players = len(players) >= 4
    is_ready = has_text and has_players

    checks = [
        ("记录已加载" if zh else "Record loaded", has_text),
        ("玩家已识别" if zh else "Players identified", has_players),
        ("准备解析" if zh else "Ready to parse", is_ready),
    ]

    with st.container(border=True):
        st.markdown(f"### {'就绪检查' if zh else 'Ready Check'}")
        for label, ok in checks:
            icon_col, text_col = st.columns([0.16, 0.84])
            with icon_col:
                st.markdown("✅" if ok else "○")
            with text_col:
                st.markdown(f"**{label}**")
        if has_players:
            st.caption(" · ".join(players[:12]) + (f" +{len(players) - 12}" if len(players) > 12 else ""))


def _current_arrow_toggles(key_prefix: str = "corr_main") -> dict[str, bool]:
    return {
        "vote": st.session_state.get(f"{key_prefix}_tog_vote", True),
        "protect": st.session_state.get(f"{key_prefix}_tog_protect", True),
        "check": st.session_state.get(f"{key_prefix}_tog_check", True),
        "death": st.session_state.get(f"{key_prefix}_tog_death", True),
    }


# ═════════════════════════════════════════════════════════════════════════════
# Step 2: Correction (visualize + correct)
# ═════════════════════════════════════════════════════════════════════════════

def _render_step_correction(lang: Language) -> None:
    zh = lang == "zh"

    # Run parse if not cached
    if st.session_state.parse_data is None:
        pipeline = WolfLensPipeline()
        with st.spinner("解析中..." if zh else "Parsing..."):
            try:
                parse_data = pipeline.parse_only(
                    st.session_state.game_text,
                    input_format=st.session_state.input_format,
                    language=lang,
                )
                configured_roles = _selected_board_roles() or parse_data["config"].roles
                configured_count = _selected_board_player_count()
                configured_players, _ = build_board_players(
                    parse_data["events"],
                    st.session_state.get("board_preset", "6"),
                    configured_players=parse_data["config"].players,
                    player_count=configured_count,
                )
                configured_config = parse_data["config"].model_copy(
                    update={
                        "players": configured_players,
                        "roles": configured_roles,
                        "win_condition": st.session_state.win_condition,
                        "has_sheriff": st.session_state.has_sheriff,
                    },
                )
                parse_data["config"] = configured_config
                st.session_state.authoritative_players = configured_players
                st.session_state.authoritative_player_count = configured_count
                parse_data["full_timeline_phases"] = build_full_timeline_phases(
                    st.session_state.game_text,
                    parse_data["events"],
                )
                st.session_state.parse_data = parse_data
                st.session_state.corrected_events = [
                    ev.model_copy() for ev in parse_data["events"]
                ]
                st.session_state.corrected_config = configured_config
            except Exception as exc:
                st.error(f"解析失败: {exc}")
                st.stop()

    parse_data = st.session_state.parse_data
    if not parse_data["events"]:
        st.info("未能解析到事件。" if zh else "No events parsed.")
        if st.button("← 返回输入"):
            reset_to_step(1)
            st.rerun()
        return

    board_preset = st.session_state.get("board_preset", "6")
    corrected_config = st.session_state.corrected_config or parse_data["config"]
    if st.session_state.get("authoritative_players"):
        display_players = list(st.session_state.authoritative_players)
    else:
        display_players, _ = build_board_players(
            st.session_state.corrected_events,
            board_preset,
            configured_players=corrected_config.players,
            player_count=_selected_board_player_count(),
        )
    phases = get_full_timeline_phases(parse_data, st.session_state.game_text, st.session_state.corrected_events)
    for ph in phases:
        ph["event_count"] = len(get_correction_phase_events(ph, st.session_state.corrected_events))

    total_phases = len(phases)
    phase_idx = max(0, min(st.session_state.current_phase_idx, total_phases - 1))
    current_phase = phases[phase_idx]
    dead_set = _compute_alive_dead_for_phase(phase_idx, phases, st.session_state.corrected_events, display_players)
    phase_alive = [p for p in display_players if p not in dead_set]
    phase_dead = [p for p in display_players if p in dead_set]
    phase_events = get_correction_phase_events(current_phase, st.session_state.corrected_events)
    speeches, votes, relations = split_phase_events(phase_events)

    st.caption(
        "按阶段检查解析结果。圆环只显示当前阶段公开可见信息，点击玩家、发言、票卡或关系记录即可修改。"
        if zh else
        "Review parsed events by phase. The ring only shows public events in the selected phase. Click a player or event to edit."
    )
    new_pi = render_phase_tabs(phases, phase_idx, lang, key_prefix="corr_phase")
    if new_pi is not None:
        st.session_state.current_phase_idx = new_pi
        st.session_state.editing_event_id = None
        st.session_state.editing_player_name = None
        st.rerun()

    left, center, right = st.columns([0.9, 3.35, 0.95])
    with left:
        render_left_info_panel_phase(
            phases, phase_idx, current_phase, display_players,
            st.session_state.corrected_events, lang,
        )

    with center:
        toggles = _current_arrow_toggles("corr_main")
        svg = generate_werewolf_circle_svg(
            players=display_players,
            alive=phase_alive,
            dead=phase_dead,
            frame_events=phase_events,
            phase=current_phase["phase"],
            toggles=toggles,
        )
        if svg:
            components.html(
                f"""<div style="width:100%;height:850px;display:flex;justify-content:center;overflow:hidden;">{svg}</div>""",
                height=880,
                scrolling=False,
            )
        render_public_phase_summary(current_phase, phase_events, lang)

        st.markdown(f"### {'玩家改名入口' if zh else 'Rename players'}")
        st.caption("头像、名字和状态都显示在圆环节点内。这里提供稳定的改名入口。" if zh else "Avatars, names, and status are rendered inside the ring. Use these stable rename shortcuts.")
        chip_cols = st.columns(min(len(display_players), 6))
        for i, p in enumerate(display_players):
            with chip_cols[i % len(chip_cols)]:
                if st.button(
                    f"改名 · {p}" if zh else f"Rename · {p}", key=f"corr_chip_{i}_{p}",
                    help=f"修改 {p} 名字" if zh else f"Rename {p}",
                    use_container_width=True,
                ):
                    st.session_state.selected_player = p
                    st.session_state.editing_player_name = p
                    st.session_state.editing_event_id = None
                    st.session_state.selected_element = f"player:{p}"

        if current_phase["phase"] == "day":
            selected_event_id = render_speech_stream(speeches, current_phase, lang, key_prefix="corr_speech")
            selected_event_id = render_vote_cards(votes, current_phase, lang, key_prefix="corr_vote") or selected_event_id
            selected_event_id = render_relation_cards(relations, current_phase, lang, key_prefix="corr_relation") or selected_event_id
        else:
            st.info("夜晚画布只展示公开死亡、出局和公开结果，不展示未公开夜间行动。" if zh else "Night canvas shows public results only.")
            selected_event_id = render_relation_cards(relations, current_phase, lang, key_prefix="corr_night_relation")
        if selected_event_id:
            st.session_state.editing_event_id = selected_event_id
            st.session_state.editing_player_name = None
            st.session_state.selected_element = f"event:{selected_event_id}"

    with right:
        try:
            right_panel = st.container(border=True)
        except TypeError:
            right_panel = st.container()
        editing_id = st.session_state.get("editing_event_id")
        editing_player = st.session_state.get("editing_player_name")
        selected_ev = None
        if editing_id:
            for ev in st.session_state.corrected_events:
                if ev.event_id == editing_id:
                    selected_ev = ev
                    break

        with right_panel:
            if editing_player:
                player_status = "存活" if editing_player in phase_alive else "出局"
                player_result = render_player_edit_form(editing_player, player_status, lang, key_prefix="corr_player")
                if player_result:
                    if player_result.get("__cancel__"):
                        st.session_state.editing_player_name = None
                        st.session_state.selected_element = None
                    else:
                        try:
                            renamed_config, renamed_events = rename_player_references(
                                st.session_state.corrected_config,
                                st.session_state.corrected_events,
                                editing_player,
                                player_result["new_name"],
                            )
                        except ValueError as exc:
                            st.error(str(exc))
                        else:
                            st.session_state.corrected_config = renamed_config
                            st.session_state.corrected_events = renamed_events
                            st.session_state.parse_data["config"] = renamed_config
                            renamed_player = player_result["new_name"].strip()
                            _apply_player_status_correction(
                                renamed_player,
                                player_result["alive_status"],
                                current_phase,
                            )
                            st.session_state.selected_player = renamed_player
                            st.session_state.editing_player_name = None
                            st.session_state.selected_element = f"player:{renamed_player}"
                            _rebuild_frames()
                            st.success("玩家名字已同步更新。" if zh else "Player name updated.")
                            st.rerun()
            elif selected_ev:
                edit_result = render_right_correction_panel(
                    current_phase, selected_ev, lang, key_prefix="corr_right",
                )

                if edit_result:
                    if edit_result.get("__cancel__"):
                        st.session_state.editing_event_id = None
                        st.session_state.selected_element = None
                        st.rerun()
                    else:
                        selected_ev.round_id = edit_result["round_id"]
                        selected_ev.phase = edit_result["phase"]
                        selected_ev.actor = edit_result["actor"]
                        selected_ev.target = edit_result["target"]
                        selected_ev.content = edit_result["content"]
                        selected_ev.public = edit_result["public"]
                        selected_ev.metadata = edit_result["metadata"]
                        for i, ce in enumerate(st.session_state.corrected_events):
                            if ce.event_id == editing_id:
                                st.session_state.corrected_events[i] = selected_ev
                                break
                        _rebuild_frames()
                        st.session_state.editing_event_id = None
                        st.success("已保存" if zh else "Saved")
                        st.rerun()
            else:
                render_right_correction_panel(current_phase, None, lang, key_prefix="corr_right")

            st.divider()
            quick_action = render_quick_fix_buttons(lang, key_prefix="corr_right")
            if quick_action == "add":
                st.session_state.show_add_form = True
                st.rerun()
            elif quick_action == "delete" and editing_id:
                st.session_state.corrected_events = [
                    ev for ev in st.session_state.corrected_events if ev.event_id != editing_id
                ]
                _rebuild_frames()
                st.session_state.editing_event_id = None
                st.success("已删除" if zh else "Deleted")
                st.rerun()
            elif quick_action == "reconnect":
                st.info("点击两个玩家来重新连接箭头。先点击来源，再点击目标。" if zh else "Click source then target player to reconnect.")
            elif quick_action == "clear":
                st.session_state.editing_event_id = None
                st.session_state.editing_player_name = None
                st.session_state.selected_player = None
                st.session_state.selected_element = None
                st.rerun()

            render_arrow_toggles(lang, key_prefix="corr_main")

        # Add event form
        if st.session_state.get("show_add_form"):
            with st.expander("+ 添加事件" if zh else "+ Add event", expanded=True):
                add_result = render_add_event_form(current_phase, lang, key_prefix="corr_add")
                if add_result:
                    new_id = _next_event_id(st.session_state.corrected_events)
                    new_ev = GameEvent(
                        event_id=new_id,
                        round_id=add_result["round_id"],
                        phase=add_result["phase"],
                        actor=add_result["actor"],
                        target=add_result["target"],
                        content=add_result["content"],
                        public=add_result["public"],
                        metadata=add_result["metadata"],
                    )
                    st.session_state.corrected_events.append(new_ev)
                    _rebuild_frames()
                    st.session_state.show_add_form = False
                    st.rerun()

        # Deselect button
        if editing_id or editing_player:
            if st.button("✕ 取消选中", key="corr_deselect", use_container_width=True):
                st.session_state.editing_event_id = None
                st.session_state.editing_player_name = None
                st.session_state.selected_player = None
                st.session_state.selected_element = None
                st.rerun()

    # ── Advanced table editor (collapsed) ──
    with st.expander("高级表格编辑" if zh else "Advanced table editor", expanded=False):
        edited_rows = render_event_table_editor(st.session_state.corrected_events, lang)
        if st.button("从表格保存", key="save_table_main", use_container_width=True):
            new_events = []
            for i, row in enumerate(edited_rows):
                new_events.append(GameEvent(
                    event_id=row.get("event_id", f"E{i + 1}"),
                    round_id=row.get("round_id", 0),
                    phase=row.get("phase", "system"),
                    actor=row.get("actor") or None,
                    target=row.get("target") or None,
                    content=row.get("content", ""),
                    public=bool(row.get("public", True)),
                    metadata={"source_text": row.get("source_text", row.get("content", ""))},
                ))
            st.session_state.corrected_events = new_events
            _rebuild_frames()
            st.rerun()

    # ── Bottom navigation ──
    st.divider()
    nc = st.columns([0.8, 1.25, 1.35])
    with nc[0]:
        if st.button("← 返回输入", key="corr_back", use_container_width=True):
            st.session_state.editing_event_id = None
            st.session_state.editing_player_name = None
            st.session_state.selected_player = None
            st.session_state.show_add_form = False
            reset_to_step(1)
            st.rerun()
    with nc[1]:
        if st.button("编辑流程 / 调整并修正", key="corr_edit_hint", use_container_width=True):
            st.session_state.show_add_form = True
            st.info("可以点击事件卡片编辑，或在右侧新增事件。" if zh else "Click an event card to edit, or add one on the right.")
    with nc[2]:
        if st.button("看起来没问题 / 确认流程", type="primary", key="corr_confirm", use_container_width=True):
            st.session_state.editing_event_id = None
            st.session_state.editing_player_name = None
            st.session_state.selected_player = None
            st.session_state.show_add_form = False
            authoritative = get_authoritative_players(
                st.session_state.corrected_config,
                st.session_state.corrected_events,
                player_count=_selected_board_player_count(),
            )
            st.session_state.authoritative_players = authoritative["players"]
            st.session_state.authoritative_player_count = authoritative["player_count"]
            st.session_state.corrected_config = st.session_state.corrected_config.model_copy(
                update={"players": authoritative["players"]},
            )
            st.session_state.step = 3
            st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
# Step 3: Output
# ═════════════════════════════════════════════════════════════════════════════

def _render_step_output(lang: Language) -> None:
    zh = lang == "zh"

    # Run analysis if not cached
    if st.session_state.analysis_result is None:
        corrected_events = st.session_state.corrected_events
        corrected_config = st.session_state.corrected_config

        if corrected_config is None or not corrected_events:
            st.error("没有可分析的数据。" if zh else "No data to analyze.")
            if st.button("← 返回输入"):
                reset_to_step(1)
                st.rerun()
            return

        pipeline = WolfLensPipeline()
        with st.spinner("分析中..." if zh else "Analyzing..."):
            try:
                result = pipeline.run_from_events(
                    config=corrected_config,
                    events=corrected_events,
                    language=lang,
                    focus_player=st.session_state.get("focus_player"),
                    tom_level_overrides=st.session_state.get("tom_overrides"),
                    user_perspective=st.session_state.get("user_perspective"),
                )
                st.session_state.analysis_result = result
                _load_feedback_overrides_for_current_game(result)
            except Exception as exc:
                st.error(f"分析失败: {exc}")
                st.stop()

    result = st.session_state.analysis_result
    if not result or not result.compact_report:
        st.error("报告生成失败。" if zh else "Report generation failed.")
        st.stop()

    players = result.config.players
    view_persp = st.session_state.get("view_perspective", "player")
    trace = result.review_agent_trace or {}
    if trace.get("fallback_used"):
        reason = trace.get("fallback_reason") or trace.get("error_type") or "unknown"
        message = (
            f"当前为本地 fallback，建议可能更模板化。原因：{reason}"
            if zh
            else f"Using local fallback; advice may sound more templated. Reason: {reason}"
        )
        st.warning(message)

    # ── Page subtitle + perspective switch ──
    top_left, top_right = st.columns([2, 1])
    with top_left:
        st.markdown(
            f'<p style="color:#888;font-size:0.82rem;margin-bottom:12px;">'
            f'{"基于当前对局数据的复盘分析。" if zh else "Review analysis based on current game data."}'
            f'</p>',
            unsafe_allow_html=True,
        )
    with top_right:
        if view_persp == "player":
            if st.button("切换为复盘视角" if zh else "Switch to Reviewer View", key="switch_to_reviewer", use_container_width=True):
                st.session_state.view_perspective = "reviewer"
                st.rerun()
        else:
            if st.button("切换为玩家视角" if zh else "Switch to Player View", key="switch_to_player", use_container_width=True):
                st.session_state.view_perspective = "player"
                st.rerun()

    st.divider()

    # ── Three output modules + right detail panel ──
    if view_persp == "player":
        # Player selector
        selected = st.selectbox(
            "选择玩家" if zh else "Select player",
            players,
            key="output_player_selector",
        )
        st.session_state.selected_player = selected
        main_col, detail_col = st.columns([2.15, 1])
        with main_col:
            _render_module_personal(result, selected, lang)
            _render_module_faction(result, lang)
            _render_module_review(result, lang)
        with detail_col:
            _render_output_detail_panel(result, selected, lang, view_persp)
    else:
        # Reviewer view: full faction + review, no player selector
        st.markdown(
            f'<div style="color:#6b4dbf;font-weight:700;font-size:0.85rem;margin-bottom:12px;">'
            f'{"复盘视角 · 整体分析" if zh else "Reviewer View · Full Analysis"}'
            f'</div>',
            unsafe_allow_html=True,
        )
        main_col, detail_col = st.columns([2.15, 1])
        with main_col:
            _render_module_faction(result, lang)
            _render_module_review(result, lang)
        with detail_col:
            _render_output_detail_panel(result, players[0] if players else "P1", lang, view_persp)

    # ── Save / Export / Share placeholders ──
    st.divider()
    ec = st.columns([1, 1, 1, 2])
    with ec[0]:
        if st.button("保存对局" if zh else "Save game", use_container_width=True, key="btn_save_memory"):
            selected_for_memory = st.session_state.get("selected_player") or (players[0] if players else "")
            try:
                result_for_memory = _result_with_feedback_overrides(result)
                save_current_game_memory(
                    raw_input_text=st.session_state.get("game_text", ""),
                    config=result_for_memory.config,
                    events=result_for_memory.events,
                    result=result_for_memory,
                    selected_player=selected_for_memory,
                    title=result_for_memory.compact_report.headline if result_for_memory.compact_report else "",
                    board_config=get_board_label(st.session_state.get("board_preset", "6"), lang),
                )
                st.success("已保存到本地记忆库" if zh else "Saved to local memory library.")
            except DuplicateMemoryError:
                st.warning("这局已经保存过" if zh else "This game has already been saved.")
            except Exception as exc:
                st.error(("保存失败：" if zh else "Save failed: ") + str(exc))
    with ec[1]:
        if st.button("导出报告", use_container_width=True, key="btn_export"):
            st.info("导出功能即将上线。目前可以截图保存。" if zh else "Export coming soon. Screenshot for now.")
    with ec[2]:
        if st.button("分享", use_container_width=True, key="btn_share"):
            st.info("分享功能即将上线。可以复制链接发送给队友。" if zh else "Share coming soon.")

    # ── Diagnostics (collapsed inside component; keep top-level to avoid nested expanders) ──
    structured = {
        "config": result.config.model_dump(),
        "events": [ev.model_dump() for ev in result.events],
        "evidence_store": {k: v.model_dump() for k, v in result.evidence_store.items()},
        "missing_info": result.missing_info.model_dump() if result.missing_info else {},
        "llm_agent_usage": result.llm_agent_usage,
        "review_agent_trace": result.review_agent_trace,
        "feedback_trace": st.session_state.get("feedback_trace", {}),
    }
    _render_flat_diagnostics(result, structured, lang, llm_status=LLMClient().status())

    # ── Navigation ──
    st.divider()
    nc = st.columns([1, 1, 3])
    with nc[0]:
        if st.button("← 返回修正", key="out_back", use_container_width=True):
            reset_to_step(2)
            st.rerun()
    with nc[1]:
        if st.button("↺ 重新开始", key="out_restart", use_container_width=True):
            reset_to_step(1)
            st.session_state.game_text = ""
            st.rerun()


def _render_output_detail_panel(result, player: str, lang: Language, mode: str) -> None:
    zh = lang == "zh"
    styled = _styled_player(result, player)
    if mode == "reviewer":
        styled = result.styled_outputs.get("factions", {}).get("reviewer", styled)
    target_id = f"faction:reviewer" if mode == "reviewer" else f"advice:player:{player}"
    styled = _apply_feedback_override_to_styled(styled, target_id)
    steps = styled.get("detail_steps", [])
    fallback = [
        {"label": "现象", "text": "场上信息还没收束。"},
        {"label": "分析", "text": "白天票型、身份声明和刀口需要分开看。"},
        {"label": "建议", "text": "先问第一理由，别急着把话说死。"},
    ]
    steps = (steps or fallback)[:3]

    title = "详细展开" if zh else "Details"
    tip = "少一点噪音，判断会更稳。" if zh else "Less noise makes the read steadier."
    detail_html = "".join(
        f"""<div class="wl-detail-step"><div class="wl-detail-step-num">{idx}</div>
        <div><b>{step.get("label", "")}</b><br><span style="color:#59647e;">{step.get("text", "")}</span></div></div>"""
        for idx, step in enumerate(steps, start=1)
    )

    st.markdown(
        f"""<div class="wl-card-soft" style="position:sticky;top:14px;">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
          <div style="font-size:1.08rem;font-weight:850;color:#44358a;">📖 {title}</div>
          <div style="font-size:1.25rem;color:#9a8cf0;">×</div>
        </div>
        <div style="height:1px;background:#e6e9ff;margin:8px 0 12px;"></div>
        {detail_html}
        <div style="margin-top:16px;background:#fff7e6;border:1px solid #f2dfaa;border-radius:18px;padding:12px 14px;display:flex;gap:10px;align-items:center;">
          {get_wolf_mascot_svg(52)}
          <div><b>{"小提示" if zh else "Tip"}</b><br><span style="color:#7d6b43;">{tip}</span></div>
        </div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.text_area(
        "可直接复制的话术" if zh else "Copyable script",
        value=styled.get("copyable_script", ""),
        height=112,
        key=f"copy-script-{mode}-{player}",
    )


def _render_flat_diagnostics(result, structured: dict, lang: Language, llm_status: dict | None = None) -> None:
    zh = lang == "zh"
    with st.expander("开发者诊断 / 高级结构化数据" if zh else "Developer diagnostics / raw data", expanded=False):
        st.markdown("**Agent 状态**" if zh else "**Agent status**")
        if llm_status:
            st.write(f"LLM：{'启用' if llm_status.get('available') else '未配置，使用本地 fallback'}")
            st.write(f"Model：{llm_status.get('model') or '-'}")
            st.write(f"Provider：{llm_status.get('provider') or '-'}")
            st.write(f"Mode：{llm_status.get('model_mode') or 'base'}")
            if llm_status.get("model_mode") == "agent_v1":
                agent_mode = llm_status.get("agent_mode") or "local_profile"
                st.info(f"Agent v1 实验模式。当前使用：{agent_mode}，本地结构化复盘，不依赖 LoRA。默认稳定报告仍保留 profile_rule_v1。")
                if agent_mode != "local_profile":
                    st.warning("当前非 local_profile 模式会优先回退本地结构化复盘；agent_v1_sft 尚未训练成功，不会接管主推理。")
            if llm_status.get("fallback_reason"):
                st.caption(f"Fallback：{llm_status['fallback_reason']}")
            if llm_status.get("model_mode") in {"sft_verified30", "bootstrap_v1_sft"}:
                st.caption("SFT adapter 仅用于整份复盘预览；主报告仍走现有 pipeline，schema 不合格时不会覆盖稳定输出。")
                if st.button("运行微调 adapter 预览", key="btn_sft_adapter_preview"):
                    selected = st.session_state.get("selected_player") or result.config.players[0]
                    st.session_state.sft_review_preview = generate_review_preview(result.config, result.events, selected)
                preview = st.session_state.get("sft_review_preview")
                if preview:
                    if preview.get("status") == "completed":
                        st.success("adapter 预览通过 schema 检查。")
                    else:
                        st.warning(f"adapter 预览未覆盖主报告：{preview.get('status')}")
                    if preview.get("issues"):
                        st.write({"issues": preview["issues"]})
                    if preview.get("output"):
                        st.json(preview["output"], expanded=False)
        st.json(result.llm_agent_usage, expanded=False)
        if result.review_agent_trace:
            trace = result.review_agent_trace
            st.markdown("**ReviewAgent Trace**" if not zh else "**ReviewAgent 轨迹**")
            st.write(
                {
                    "llm_enabled": trace.get("llm_enabled"),
                    "DeepSeek": "已调用" if trace.get("deepseek_called") else "未调用",
                    "deepseek_called": trace.get("deepseek_called"),
                    "model": trace.get("model"),
                    "provider": trace.get("provider"),
                    "reasoning_model": trace.get("reasoning_model"),
                    "alignment_model": trace.get("alignment_model"),
                    "reasoning_configured": trace.get("reasoning_configured"),
                    "reasoning_used": trace.get("reasoning_used"),
                    "alignment_used": trace.get("alignment_used"),
                    "style_critic_used": trace.get("style_critic_used"),
                    "fallback_used": trace.get("fallback_used"),
                    "fallback_reason": trace.get("fallback_reason"),
                    "error_type": trace.get("error_type"),
                    "latency_ms": trace.get("latency_ms"),
                    "token_usage": trace.get("token_usage"),
                    "style_hints": trace.get("style_hints", []),
                    "card_ids_used": trace.get("card_ids_used", []),
                    "warnings": trace.get("warnings", []),
                }
            )
            st.json(trace.get("tool_steps", []), expanded=False)

        st.markdown("**分析路径说明**" if zh else "**Analysis route**")
        route = result.routing_decision
        if route:
            st.write(
                {
                    "situation_type": route.situation_type,
                    "confidence": round(route.confidence, 2),
                    "selected_analyzers": route.selected_analyzers,
                    "missing_info_flags": route.missing_info_flags,
                    "requires_tom": route.requires_tom,
                    "requires_counterfactual": route.requires_counterfactual,
                }
            )

        st.markdown("**缺失信息 / 反事实 / 原始结构**" if zh else "**Missing info / counterfactuals / raw data**")
        if result.detailed_report:
            st.caption("缺失信息" if zh else "Missing information")
            for item in result.detailed_report.missing_info[:8]:
                st.caption(f"· {item}")
            st.caption("反事实推演" if zh else "Counterfactuals")
            for item in result.detailed_report.counterfactuals[:5]:
                st.caption(f"· {item}")
        st.json(structured, expanded=False)


def _render_module_personal(result, player: str, lang: Language) -> None:
    """Personal advice module."""
    zh = lang == "zh"
    advice = result.player_advices.get(player) or result.player_advices.get(player.upper())
    target_id = f"advice:player:{player}"
    styled = _apply_feedback_override_to_styled(_styled_player(result, player), target_id)
    avatar = svg_to_data_img(get_avatar_by_player(player, 112), size=112, alt=player)
    st.markdown(
        _natural_advice_card_html(
            "个人建议" if zh else "Personal Advice",
            avatar,
            styled.get("natural_text", ""),
            "#8f6bff",
            "#f4f0ff",
            "查看结构化依据" if zh else "View structured basis",
        ),
        unsafe_allow_html=True,
    )
    _render_inline_advice_editor(
        target_type="personal_advice",
        target_id=target_id,
        styled=styled,
        related_event_ids=_related_event_ids_for_player(result, player),
        related_evidence_ids=_related_evidence_ids_for_player(result, player),
        lang=lang,
        key_prefix=f"inline_personal_{player}",
    )
    with st.expander("查看结构化依据" if zh else "View structured basis", expanded=False):
        st.write(styled.get("natural_text", ""))
        st.code(styled.get("copyable_script", ""), language=None)
        _render_structured_basis(styled, zh)
        if advice:
            st.markdown(f"**最不该说的话**：{advice.avoid_sentence}")
            for idx, strategy in enumerate(advice.strategies[:3], start=1):
                st.caption(f"{idx}. {strategy.action}｜收益：{strategy.benefit}｜风险：{strategy.risk}")
        else:
            st.caption("暂无更细建议。")
        _render_feedback_controls(
            target_type="advice",
            target_id=target_id,
            original_text=styled.get("natural_text", ""),
            related_event_ids=_related_event_ids_for_player(result, player),
            related_evidence_ids=_related_evidence_ids_for_player(result, player),
            lang=lang,
            key_prefix=f"fb_personal_{player}",
        )


def _render_module_faction(result, lang: Language) -> None:
    """Faction advice module."""
    zh = lang == "zh"
    choice = st.radio(
        "阵营建议" if zh else "Faction advice",
        ["good", "wolf"],
        format_func=lambda value: {"good": "好人阵营", "wolf": "狼人阵营"}[value] if zh else {"good": "Good side", "wolf": "Wolf side"}[value],
        horizontal=True,
        key="faction_advice_choice",
    )
    styled = _faction_card_payload(result, choice)
    target_id = f"advice:faction:{choice}"
    styled = _apply_feedback_override_to_styled(styled, target_id)
    if not styled:
        st.info("暂无该阵营建议" if zh else "No advice for this faction yet.")
        return
    fallback = {
        "good": ["场上存在公开分歧", "好人需要先拆发言和票型", "先追问焦点位的第一理由"],
        "wolf": ["场上存在公开分歧", "狼人可以利用错位但要避免动作过齐", "顺着公开信息拆散票型"],
    }[choice]
    title = "好人阵营建议" if choice == "good" and zh else (
        "狼人阵营建议" if zh else ("Good Faction Advice" if choice == "good" else "Werewolf Faction Advice")
    )
    st.markdown(
        _natural_advice_card_html(
            title,
            get_chibi_for_faction(),
            styled.get("natural_text", " ".join(fallback)),
            "#44bd75",
            "#eefcf3",
            "查看结构化依据" if zh else "View structured basis",
        ),
        unsafe_allow_html=True,
    )
    with st.expander("查看结构化依据" if zh else "View structured basis", expanded=False):
        st.write(styled.get("natural_text", ""))
        st.code(styled.get("copyable_script", ""), language=None)
        _render_structured_basis(styled, zh)
        if choice == "wolf" and result.wolf_analysis:
            st.markdown("**狼人阵营可利用的局势**" if zh else "**Situations the wolf side can exploit**")
            for item in result.wolf_analysis.wolf_strategy_options[:3]:
                st.caption("· " + (item.get("action", str(item)) if isinstance(item, dict) else str(item)))
        elif choice == "good" and result.good_advice:
            st.markdown("**好人阵营下一步**" if zh else "**Good-side next steps**")
            for item in result.good_advice.information_gain_actions[:3]:
                st.caption("· " + (item.get("action", str(item)) if isinstance(item, dict) else str(item)))
        _render_feedback_controls(
            target_type="advice",
            target_id=target_id,
            original_text=styled.get("natural_text", ""),
            related_event_ids=_all_visible_event_ids(result),
            related_evidence_ids=_all_top_evidence_ids(result),
            lang=lang,
            key_prefix=f"fb_faction_{choice}",
        )


def _render_module_review(result, lang: Language) -> None:
    """Review summary module."""
    zh = lang == "zh"
    compact = result.compact_report
    target_id = "claim:recap"
    styled = _apply_feedback_override_to_styled(result.styled_outputs.get("recap", {}), target_id)
    st.markdown(
        _natural_advice_card_html(
            "复盘总结" if zh else "Review Summary",
            get_wolf_mascot_svg(110),
            styled.get("natural_text", ""),
            "#4a82ff",
            "#f2f7ff",
            "查看结构化依据" if zh else "View structured basis",
        ),
        unsafe_allow_html=True,
    )
    with st.expander("查看结构化依据" if zh else "View structured basis", expanded=False):
        st.write(styled.get("natural_text", ""))
        st.code(styled.get("copyable_script", ""), language=None)
        _render_structured_basis(styled, zh)
        if compact and compact.top_evidence:
            for item in compact.top_evidence[:3]:
                st.caption(f"· {item.get('证据') or item.get('Evidence') or ''} — {item.get('影响') or item.get('Impact') or ''}")
        _render_feedback_controls(
            target_type="claim",
            target_id=target_id,
            original_text=styled.get("natural_text", ""),
            related_event_ids=_all_visible_event_ids(result),
            related_evidence_ids=_all_top_evidence_ids(result),
            lang=lang,
            key_prefix="fb_recap",
        )


def _current_feedback_game_id(result) -> str:
    return stable_game_id(
        result.config,
        result.events,
        raw_text=st.session_state.get("game_text", ""),
    )


def _load_feedback_overrides_for_current_game(result) -> None:
    game_id = _current_feedback_game_id(result)
    try:
        loaded = latest_revisions_for_game(game_id)
    except Exception as exc:
        st.session_state.feedback_trace.setdefault("feedback_warnings", []).append(str(exc))
        return
    if loaded:
        st.session_state.feedback_overrides.update(loaded)
        st.session_state.feedback_trace["feedback_applied"] = sorted(loaded)
        st.session_state.feedback_trace["user_modified_outputs"].update(loaded)


def _apply_feedback_override_to_styled(styled: dict, target_id: str) -> dict:
    overrides = st.session_state.get("feedback_overrides", {})
    revision = overrides.get(target_id)
    if not revision:
        return styled or {}
    patched = dict(styled or {})
    patched["natural_text"] = revision
    patched["copyable_script"] = f"你可以直接这样说：{revision}"
    chain = patched.get("short_chain") or []
    while len(chain) < 3:
        chain.append("")
    if chain:
        chain[2] = revision[:42] + ("…" if len(revision) > 42 else "")
    patched["short_chain"] = chain[:3]
    steps = list(patched.get("detail_steps") or [])
    if steps:
        steps[-1] = {**steps[-1], "text": revision}
    patched["detail_steps"] = steps
    patched["user_modified"] = True
    return patched


def _result_with_feedback_overrides(result):
    overrides = st.session_state.get("feedback_overrides", {})
    if not overrides:
        return result
    styled_outputs = dict(result.styled_outputs or {})
    players = dict(styled_outputs.get("players", {}))
    for player, payload in list(players.items()):
        players[player] = _apply_feedback_override_to_styled(payload, f"advice:player:{player}")
    factions = dict(styled_outputs.get("factions", {}))
    for faction, payload in list(factions.items()):
        factions[faction] = _apply_feedback_override_to_styled(payload, f"advice:faction:{faction}")
    recap = _apply_feedback_override_to_styled(styled_outputs.get("recap", {}), "claim:recap")
    styled_outputs.update({"players": players, "factions": factions, "recap": recap})
    return result.model_copy(update={"styled_outputs": styled_outputs})


def _render_feedback_controls(
    *,
    target_type: str,
    target_id: str,
    original_text: str,
    related_event_ids: list[str],
    related_evidence_ids: list[str],
    lang: Language,
    key_prefix: str,
) -> None:
    zh = lang == "zh"
    st.divider()
    st.caption("修正这条建议" if zh else "Correct this suggestion")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("👍 有用" if zh else "👍 Useful", key=f"{key_prefix}_accept", use_container_width=True):
            _record_feedback_action(target_type, target_id, original_text, "accept", "", "", related_event_ids, related_evidence_ids, False)
            st.success("已记录到当前局反馈。" if zh else "Feedback noted for this game.")
    with c2:
        if st.button("👎 不准" if zh else "👎 Off", key=f"{key_prefix}_reject", use_container_width=True):
            _record_feedback_action(target_type, target_id, original_text, "reject", "", "用户认为判断不准", related_event_ids, related_evidence_ids, False)
            st.warning("已标记为不准；不会写入长期记忆。" if zh else "Marked as inaccurate; not saved to memory.")
    with c3:
        if st.button("⚠️ 证据不足" if zh else "⚠️ Needs evidence", key=f"{key_prefix}_evidence", use_container_width=True):
            _record_feedback_action(target_type, target_id, original_text, "needs_evidence", "", "用户认为证据不足", related_event_ids, related_evidence_ids, False)
            st.warning("已标记为证据不足。" if zh else "Marked as needing evidence.")
    with c4:
        if st.button("✏️ 修改" if zh else "✏️ Edit", key=f"{key_prefix}_edit_open", use_container_width=True):
            st.session_state[f"{key_prefix}_editing"] = True
    if st.session_state.get(f"{key_prefix}_editing"):
        with st.form(f"{key_prefix}_edit_form"):
            revision = st.text_area(
                "改写后的建议" if zh else "Edited suggestion",
                value=st.session_state.get("feedback_overrides", {}).get(target_id, original_text),
                height=120,
                key=f"{key_prefix}_revision",
            )
            reason = st.text_input(
                "为什么这样改（可选）" if zh else "Reason (optional)",
                key=f"{key_prefix}_reason",
                placeholder="例如：语气太强硬、证据不足、想先给追问问题" if zh else "e.g. too strong, lacks evidence, ask first",
            )
            opt_in = st.checkbox(
                "📌 记住这种改法（写入本地反馈记忆）" if zh else "📌 Remember this correction locally",
                key=f"{key_prefix}_opt_in",
                value=False,
            )
            submitted = st.form_submit_button("保存修改" if zh else "Save edit", type="primary")
            cancelled = st.form_submit_button("取消" if zh else "Cancel")
        if submitted:
            _record_feedback_action(target_type, target_id, original_text, "edit", revision, reason, related_event_ids, related_evidence_ids, opt_in)
            st.session_state.feedback_overrides[target_id] = revision
            st.session_state.feedback_trace["user_modified_outputs"][target_id] = revision
            st.session_state[f"{key_prefix}_editing"] = False
            st.success("已使用你的修正版。" if zh else "Your revision is now used.")
            st.rerun()
        if cancelled:
            st.session_state[f"{key_prefix}_editing"] = False


def _render_inline_advice_editor(
    *,
    target_type: str,
    target_id: str,
    styled: dict,
    related_event_ids: list[str],
    related_evidence_ids: list[str],
    lang: Language,
    key_prefix: str,
) -> None:
    zh = lang == "zh"
    original_text = str(styled.get("natural_text") or "")
    if st.button("编辑建议" if zh else "Edit advice", key=f"{key_prefix}_open", use_container_width=False):
        st.session_state[f"{key_prefix}_editing"] = True
    if not st.session_state.get(f"{key_prefix}_editing"):
        return
    with st.form(f"{key_prefix}_form"):
        revision = st.text_area(
            "直接改成你想要的复盘说法" if zh else "Rewrite this advice in your own review style",
            value=st.session_state.get("feedback_overrides", {}).get(target_id, original_text),
            height=132,
            key=f"{key_prefix}_revision",
        )
        reason_choice = st.selectbox(
            "为什么这样改" if zh else "Why this edit?",
            ["太模板化", "太强硬", "证据不足", "不像我的复盘习惯", "其他"]
            if zh
            else ["Too templated", "Too strong", "Needs evidence", "Not my review style", "Other"],
            key=f"{key_prefix}_reason_choice",
        )
        reason_extra = st.text_input("补充说明（可选）" if zh else "Extra note (optional)", key=f"{key_prefix}_reason_extra")
        scope = st.radio(
            "使用范围" if zh else "Apply scope",
            ["仅本局使用", "记住这种改法", "作为同类建议风格参考"]
            if zh
            else ["This game only", "Remember this edit", "Use for similar advice style"],
            horizontal=True,
            key=f"{key_prefix}_scope",
        )
        submitted = st.form_submit_button("保存建议" if zh else "Save advice", type="primary")
        cancelled = st.form_submit_button("取消" if zh else "Cancel")
    if cancelled:
        st.session_state[f"{key_prefix}_editing"] = False
        return
    if submitted:
        opt_in = scope != ("仅本局使用" if zh else "This game only")
        apply_scope = "future_similar_cases" if scope == ("作为同类建议风格参考" if zh else "Use for similar advice style") else ("future_all_reports" if opt_in else "current_game")
        reason = "；".join(part for part in [reason_choice, reason_extra] if str(part).strip())
        _record_feedback_action(
            target_type,
            target_id,
            original_text,
            "edit",
            revision,
            reason,
            related_event_ids,
            related_evidence_ids,
            opt_in,
            focus_type=str(styled.get("focus_type") or ""),
            apply_scope=apply_scope,
        )
        st.session_state.feedback_overrides[target_id] = revision
        st.session_state.feedback_trace["user_modified_outputs"][target_id] = revision
        st.session_state[f"{key_prefix}_editing"] = False
        st.success("已使用你的修正版。" if zh else "Your revision is now used.")
        st.rerun()


def _record_feedback_action(
    target_type: str,
    target_id: str,
    original_text: str,
    user_action: str,
    user_revision: str,
    reason: str,
    related_event_ids: list[str],
    related_evidence_ids: list[str],
    opt_in_memory: bool,
    focus_type: str = "",
    apply_scope: str | None = None,
) -> None:
    result = st.session_state.get("analysis_result")
    if result is None:
        return
    game_id = _current_feedback_game_id(result)
    record = make_feedback_record(
        game_id=game_id,
        target_type=target_type,
        target_id=target_id,
        original_text=original_text,
        user_action=user_action,
        user_revision=user_revision,
        reason=reason,
        related_event_ids=related_event_ids,
        related_evidence_ids=related_evidence_ids,
        focus_type=focus_type,
        apply_scope=apply_scope or ("this_game_only" if not opt_in_memory else "future_all_reports"),
        opt_in_memory=opt_in_memory,
    )
    st.session_state.feedback_trace.setdefault("feedback_applied", []).append(record["feedback_id"])
    if user_action == "edit" and user_revision:
        st.session_state.feedback_trace.setdefault("user_modified_outputs", {})[target_id] = user_revision
    if opt_in_memory:
        try:
            _, rule = save_feedback_with_optional_preference(record)
            if rule:
                st.session_state.feedback_trace.setdefault("preference_rules", []).append(rule.get("preference_id"))
            if record.get("warnings"):
                st.session_state.feedback_trace.setdefault("feedback_warnings", []).extend(record["warnings"])
        except Exception as exc:
            st.session_state.feedback_trace.setdefault("feedback_warnings", []).append(str(exc))
    else:
        if record.get("warnings"):
            st.session_state.feedback_trace.setdefault("feedback_warnings", []).extend(record["warnings"])


def _related_event_ids_for_player(result, player: str) -> list[str]:
    ids: list[str] = []
    for event in result.events:
        if event.actor == player or event.target == player:
            ids.append(event.event_id)
    return ids[:12]


def _related_evidence_ids_for_player(result, player: str) -> list[str]:
    ids: list[str] = []
    for card in result.evidence_cards:
        if player in card.affected_players:
            ids.append(card.evidence_id)
    return ids[:12]


def _all_visible_event_ids(result) -> list[str]:
    return [event.event_id for event in result.events if event.public][:20]


def _all_top_evidence_ids(result) -> list[str]:
    if not result.compact_report:
        return []
    ids: list[str] = []
    for item in result.compact_report.top_evidence[:5]:
        for key in ("evidence_ids", "证据ID", "Evidence IDs"):
            value = item.get(key) if isinstance(item, dict) else None
            if isinstance(value, list):
                ids.extend(str(v) for v in value)
            elif isinstance(value, str):
                ids.append(value)
    if not ids:
        ids = [card.evidence_id for card in result.evidence_cards[:5]]
    return list(dict.fromkeys(ids))


def get_chibi_for_faction() -> str:
    return svg_to_data_img(get_avatar_by_player("P5", 110), size=110, alt="faction")


def _styled_player(result, player: str) -> dict:
    players = result.styled_outputs.get("players", {}) if result.styled_outputs else {}
    return players.get(player) or players.get(player.upper()) or players.get("我自己") or {}


def _faction_card_payload(result, faction: str) -> dict:
    factions = result.styled_outputs.get("factions", {}) if result.styled_outputs else {}
    return factions.get(faction) or {}


def _logic_chain_card_html(title: str, avatar_html: str, nodes: list[tuple[str, str]], accent: str, bg: str, detail_label: str) -> str:
    def esc(value: str) -> str:
        return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    node_html = []
    for idx, (label, body) in enumerate(nodes):
        node_html.append(
            f"""<div style="flex:1;background:#fff;border:1px solid {accent}44;border-radius:20px;padding:14px 16px;min-height:86px;">
            <div style="font-weight:850;color:{accent};font-size:.92rem;margin-bottom:6px;">{esc(label)}：</div>
            <div style="color:#263351;font-size:.92rem;line-height:1.45;">{esc(str(body)[:86])}</div>
            </div>"""
        )
        if idx < len(nodes) - 1:
            node_html.append(f'<div style="font-size:2rem;color:{accent};font-weight:900;padding:18px 4px 0;">→</div>')

    return f"""<div class="wl-output-card" style="background:{bg};">
    <div style="display:flex;gap:18px;align-items:center;">
      <div style="width:118px;flex:0 0 118px;display:flex;align-items:center;justify-content:center;">{avatar_html}</div>
      <div style="flex:1;">
        <div style="font-size:1.15rem;font-weight:900;color:#24345f;margin-bottom:14px;">{esc(title)}</div>
        <div style="display:flex;align-items:stretch;gap:10px;">{''.join(node_html)}</div>
        <div style="margin-top:12px;color:{accent};font-weight:800;font-size:.86rem;">☝ {esc(detail_label)}</div>
      </div>
    </div>
    </div>"""


def _natural_advice_card_html(title: str, avatar_html: str, natural_text: str, accent: str, bg: str, detail_label: str) -> str:
    def esc(value: str) -> str:
        return str(value or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    text = esc(natural_text or "这轮先把公开信息拆清楚，别急着把话说死。")
    return f"""<div class="wl-output-card" style="background:{bg};">
    <div style="display:flex;gap:18px;align-items:center;">
      <div style="width:118px;flex:0 0 118px;display:flex;align-items:center;justify-content:center;">{avatar_html}</div>
      <div style="flex:1;">
        <div style="font-size:1.15rem;font-weight:900;color:#24345f;margin-bottom:12px;">{esc(title)}</div>
        <div style="background:#fff;border:1px solid {accent}33;border-radius:20px;padding:16px 18px;color:#263351;font-size:1rem;line-height:1.75;box-shadow:0 8px 22px rgba(70,88,150,.08);">
          {text}
        </div>
        <div style="margin-top:12px;color:{accent};font-weight:800;font-size:.86rem;">☝ {esc(detail_label)}</div>
      </div>
    </div>
    </div>"""


def _render_structured_basis(styled: dict, zh: bool) -> None:
    focus_type = styled.get("focus_type")
    player_context = styled.get("player_context") or {}
    if focus_type:
        st.caption(("复查切入点：" if zh else "Focus type: ") + str(focus_type))
    if player_context:
        def _lines(key: str, label: str, limit: int = 3) -> None:
            values = player_context.get(key) or []
            if not values:
                return
            st.caption(label)
            for item in values[:limit]:
                if isinstance(item, dict):
                    event_id = item.get("event_id", "")
                    text = item.get("text") or item.get("content") or ""
                    actor = item.get("actor", "")
                    target = item.get("target", "")
                    prefix = f"{event_id} " if event_id else ""
                    if actor or target:
                        prefix += f"{actor}->{target} "
                    st.caption("· " + prefix + str(text))
                else:
                    st.caption("· " + str(item))

        _lines("key_speeches", "关键发言" if zh else "Key speeches")
        _lines("vote_actions", "投票动作" if zh else "Vote actions")
        _lines("received_votes", "收到的票" if zh else "Received votes")
        _lines("conflicts", "相关冲突" if zh else "Conflicts")
        _lines("public_results_related", "相关公开结果" if zh else "Related public results")
        if player_context.get("unresolved_question"):
            st.caption(("待追问：" if zh else "Unresolved question: ") + str(player_context["unresolved_question"]))
    steps = styled.get("detail_steps") or []
    if steps:
        st.caption("结构化依据" if zh else "Structured basis")
        for step in steps[:3]:
            label = step.get("label", "")
            text = step.get("text", "")
            st.caption(f"· {label}：{text}" if zh else f"· {label}: {text}")
    evidence_ids = styled.get("evidence_ids") or []
    if evidence_ids:
        st.caption(("证据：" if zh else "Evidence: ") + "、".join(map(str, evidence_ids)))


if __name__ == "__main__":
    main()
